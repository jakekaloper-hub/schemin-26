import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import * as THREE from '../vendor/three.module.js';
import {projectAtlas} from '../../src/observer-world.mjs';
import {spatialBindings} from '../spatial.mjs';
import {buildAtlasSiteAssets} from '../atlas-site-assets.mjs';

const source=JSON.parse(readFileSync(new URL('../../../../world/data/locations.json',import.meta.url),'utf8'));
const bindings=spatialBindings({locations:projectAtlas(source.locations)});
const build=()=>buildAtlasSiteAssets(THREE,bindings,()=>4);

test('all four existing Atlas water candidates share scene fog at the displaced water position',()=>{
 const a=build();
 try{
  assert.deepEqual(a.water.map(w=>w.kind).sort(),['mire','mountain lake','sheltered port','watercourse crossing']);
  for(const {mesh,material:m} of a.water){
   assert.equal(m.fog,true);
   assert.equal(m.transparent,true);
   assert.equal(m.depthWrite,false);
   assert.equal(mesh.geometry.getAttribute('position').count,393);
   assert.equal(mesh.castShadow,false);
   for(const key of Object.keys(THREE.UniformsLib.fog))assert.ok(m.uniforms[key],key);
   assert.match(m.vertexShader,/^\s*#include <fog_pars_vertex>\s*$/m);
   assert.match(m.vertexShader,/vec4 mvPosition=modelViewMatrix\*vec4\(p,1\.\);\s*gl_Position=projectionMatrix\*mvPosition;\s*#include <fog_vertex>/);
   assert.match(m.fragmentShader,/^\s*#include <fog_pars_fragment>\s*$/m);
   assert.match(m.fragmentShader,/gl_FragColor=vec4\(c,\.87\*edge\);/);
   assert.match(m.fragmentShader,/#include <tonemapping_fragment>\s*#include <colorspace_fragment>\s*#include <fog_fragment>/);
   assert.doesNotMatch(m.vertexShader+m.fragmentShader,/\buStorm\b|\buWeather\b|\buGlobalCalm\b/);
  }
 }finally{a.dispose();}
});

test('Atlas water fog uniforms remain independent across sites and repeated builds',()=>{
 const a=build(),b=build();
 try{
  const m=[...a.water,...b.water].map(w=>w.material);
  assert.equal(m.length,8);
  for(const key of Object.keys(THREE.UniformsLib.fog))assert.equal(new Set(m.map(x=>x.uniforms[key])).size,8,key);
  assert.equal(new Set(m.map(x=>x.uniforms.fogColor.value)).size,8);
  const old=m[1].uniforms.fogDensity.value;
  m[0].uniforms.fogDensity.value=.018;
  assert.equal(m[1].uniforms.fogDensity.value,old);
 }finally{a.dispose();b.dispose();}
});

test('native fog is RGB only and ordinary Atlas motion remains independent of calm and historical authority',()=>{
 const before=JSON.stringify(bindings),a=build();
 try{
  assert.match(THREE.ShaderChunk.fog_vertex,/vFogDepth = - mvPosition\.z/);
  assert.match(THREE.ShaderChunk.fog_fragment,/gl_FragColor\.rgb\s*=\s*mix/);
  assert.doesNotMatch(THREE.ShaderChunk.fog_fragment,/gl_FragColor\.a\s*=/);
  a.tick(2,{globalCalm:true,storm:0});
  for(const w of a.water)w.material.uniforms.uLightLevel.value=.32;
  a.tick(7,{globalCalm:true,storm:0});a.tick(12,{paused:true});
  for(const w of a.water){
   assert.equal(w.material.uniforms.uTime.value,7);
   assert.equal(w.material.uniforms.uLightLevel.value,.32);
  }
  assert.equal(a.worldMutationAllowed,false);
  assert.equal(a.weatherMutationAllowed,false);
  assert.deepEqual(a.principalCharacters,[]);
  assert.equal(JSON.stringify(bindings),before);
 }finally{a.dispose();}
});
