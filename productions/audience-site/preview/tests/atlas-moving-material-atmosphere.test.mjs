import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import * as THREE from '../vendor/three.module.js';
import {projectAtlas} from '../../src/observer-world.mjs';
import {spatialBindings} from '../spatial.mjs';
import {buildAtlasSiteAssets} from '../atlas-site-assets.mjs';
const source=JSON.parse(readFileSync(new URL('../../../../world/data/locations.json',import.meta.url),'utf8'));
const bindings=spatialBindings({locations:projectAtlas(source.locations)}),before=JSON.stringify(bindings);
const build=()=>buildAtlasSiteAssets(THREE,bindings,()=>4);
const get=(a,id,name)=>a.locations.find(x=>x.id===id).group.children.filter(o=>o.name===name);
function moving(a){
 const objects=[
  get(a,'LOC-RED-RUINS','Moving predator banner · candidate cloth'),
  get(a,'LOC-CHILI-STABLE','Authored pit smoke'),
  get(a,'LOC-CHINS-ROAD-COMMONS','Authored pit smoke'),
  get(a,'LOC-TDS-CHILI-SHARED-MARCH','Shared March swaying bank reeds · candidate')
 ];
 assert.deepEqual(objects.map(o=>o.length),[2,2,2,1]);
 for(const list of objects)assert.ok(list.every(o=>o.material===list[0].material));
 return objects.map(o=>o[0].material);
}
test('existing moving Atlas materials use native scene fog and RGB-only shared-clock response',()=>{
 const a=build();
 try{
  const materials=moving(a);
  for(const [i,m] of materials.entries()){
   assert.equal(m.fog,true);
   for(const key of Object.keys(THREE.UniformsLib.fog))assert.ok(m.uniforms[key],key);
   assert.match(m.vertexShader,/^\s*#include <fog_pars_vertex>\s*$/m);
   assert.match(m.vertexShader,/vec4 mvPosition=modelViewMatrix\*vec4\((p|position),1\.\);\s*gl_Position=projectionMatrix\*mvPosition;\s*#include <fog_vertex>/);
   assert.match(m.fragmentShader,/^\s*#include <fog_pars_fragment>\s*$/m);
   assert.match(m.fragmentShader,/gl_FragColor\.rgb\*=\.45\+\.55\*clamp\(uLightLevel,0\.,1\.\);\s*#include <tonemapping_fragment>\s*#include <colorspace_fragment>\s*#include <fog_fragment>/);
   assert.doesNotMatch(m.vertexShader+m.fragmentShader,/\buStorm\b|\buWeather\b|\buGlobalCalm\b/);
   assert.equal(m.transparent,i===1||i===2);
   assert.equal(m.depthWrite,i===0||i===3);
  }
  assert.match(materials[1].fragmentShader,/gl_FragColor=vec4\(vec3\(grey\*\.99,grey\*\.995,grey\),a\);/);
  assert.match(materials[2].fragmentShader,/gl_FragColor=vec4\(\.64,\.64,\.58,a\*\.2\);/);
  assert.equal(a.locations.length,20);assert.equal(a.water.length,4);
  assert.equal(JSON.stringify(bindings),before);
 }finally{a.dispose();}
});
test('instance fog is isolated and light changes cannot advance paused ordinary motion',()=>{
 const a=build(),b=build();
 try{
  const m=moving(a),n=moving(b),all=[...m,...n];
  for(const key of Object.keys(THREE.UniformsLib.fog))assert.equal(new Set(all.map(x=>x.uniforms[key])).size,8,key);
  assert.equal(new Set(all.map(x=>x.uniforms.fogColor.value)).size,8);
  for(const x of m)assert.equal(x.uniforms.uLightLevel,m[0].uniforms.uLightLevel);
  assert.notEqual(m[0].uniforms.uLightLevel,n[0].uniforms.uLightLevel);
  a.tick(3,{storm:0,globalCalm:true});a.setAmbientLight(.32);a.tick(7,{storm:0,globalCalm:true});
  a.tick(20,{paused:true});a.setAmbientLight(.62);
  for(const x of m){assert.equal(x.uniforms.uTime.value,7);assert.equal(x.uniforms.uLightLevel.value,.62);}
  for(const x of n){assert.equal(x.uniforms.uTime.value,0);assert.equal(x.uniforms.uLightLevel.value,1);}
  for(const w of a.water)assert.equal(w.material.uniforms.uTime.value,7);
  assert.equal(a.worldMutationAllowed,false);assert.equal(a.weatherMutationAllowed,false);
  assert.equal(JSON.stringify(bindings),before);
  a.dispose();a.setAmbientLight(.9);assert.equal(m[0].uniforms.uLightLevel.value,.62);
 }finally{a.dispose();b.dispose();}
});
test('renderer supplies existing Eastern-clock strength outside animation pause gate',()=>{
 const code=readFileSync(new URL('../three-world.mjs',import.meta.url),'utf8');
 assert.match(code,/regional\.setAmbientLight\?\.\(strength\);\s*atlasSites\?\.setAmbientLight\?\.\(strength\);/);
});
