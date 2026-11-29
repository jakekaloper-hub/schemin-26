import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import * as THREE from '../vendor/three.module.js';
import {buildRegionalAssets} from '../regional-assets.mjs';

const atlas=JSON.parse(readFileSync(new URL('../../../../world/data/locations.json',import.meta.url),'utf8'));
const ids=['LOC-TDS-WATERFALL-TEMPLE','LOC-MUD-DOGS-SWAMP','LOC-COUNTRY-CLUB-JACKSON'];
const bindings=ids.map(id=>{
 const p=atlas.locations.find(l=>l.id===id);
 assert.ok(p,id);
 return {id,anchor:[p.abstract_position[0],0,p.abstract_position[1]],
   canonStatus:p.canon_status,landmarks:p.persistent_landmarks};
});
const build=()=>buildRegionalAssets(THREE,bindings,()=>2);
const mist=a=>a.locations.find(l=>l.id===ids[0]).group.getObjectByName('Candidate waterfall plunge mist');

test('existing Temple spray participates in native atmospheric depth using the displaced position',()=>{
 const a=build();
 try {
  const o=mist(a),m=o.material;
  assert.ok(o.isPoints);assert.equal(o.geometry.getAttribute('position').count,144);
  assert.equal(a.root.getObjectsByProperty('name',o.name).length,1);
  assert.equal(m.fog,true);assert.equal(m.transparent,true);assert.equal(m.depthWrite,false);
  for(const name of Object.keys(THREE.UniformsLib.fog))assert.ok(m.uniforms[name],name);
  assert.match(m.vertexShader,/^\s*#include <fog_pars_vertex>\s*$/m);
  assert.match(m.vertexShader,/p\.z\+=aDrift\.z\*age\*\(\.10\+\.32\*age\);[\s\S]*vec4 mvPosition=modelViewMatrix\*vec4\(p,1\.\);\s*vec4 view=mvPosition;/);
  assert.match(m.vertexShader,/gl_Position=projectionMatrix\*view;\s*#include <fog_vertex>/);
  assert.match(m.fragmentShader,/^\s*#include <fog_pars_fragment>\s*$/m);
  assert.match(m.fragmentShader,/gl_FragColor=vec4\(scatter\*clamp\(uLightLevel,\.30,1\.\),alpha\);\s*#include <tonemapping_fragment>\s*#include <colorspace_fragment>\s*#include <fog_fragment>/);
  assert.match(m.vertexShader,/vViewFade=1\.-\.25\*smoothstep\(7\.,85\.,-view\.z\)/);
  assert.match(m.fragmentShader,/float alpha=feather\*vOpacity\*\(\.16\+\.07\*core\)\*vViewFade/);
  assert.match(THREE.ShaderChunk.fog_vertex,/vFogDepth = - mvPosition\.z/);
  assert.match(THREE.ShaderChunk.fog_fragment,/gl_FragColor\.rgb\s*=\s*mix/);
  assert.doesNotMatch(THREE.ShaderChunk.fog_fragment,/gl_FragColor\.a\s*=/);
 }finally{a.dispose();}
});

test('spray fog bindings are isolated from other water and separate builds',()=>{
 const a=build(),b=build();
 try{
  const ms=[mist(a).material,mist(b).material,...a.water.map(w=>w.material)];
  assert.equal(new Set(ms.map(m=>m.uniforms.fogColor)).size,ms.length);
  assert.equal(new Set(ms.map(m=>m.uniforms.fogColor.value)).size,ms.length);
  const old=ms[1].uniforms.fogDensity.value;
  ms[0].uniforms.fogDensity.value=.002;
  assert.equal(ms[1].uniforms.fogDensity.value,old);
 }finally{a.dispose();b.dispose();}
});

test('ordinary spray remains independent of weather calm and holds on explicit pause',()=>{
 const source=JSON.stringify(atlas),before=JSON.stringify(bindings),a=build();
 try{
  const o=mist(a),m=o.material;
  m.uniforms.uLightLevel.value=.42;m.uniforms.uPixelRatio.value=1.5;
  a.tick(3,{storm:0,globalCalm:true});a.tick(7,{storm:0,globalCalm:true});
  assert.equal(m.uniforms.uTime.value,7);
  assert.ok(a.water.every(w=>w.material.uniforms.uTime.value===7));
  a.tick(12,{storm:0,globalCalm:true,paused:true});
  assert.equal(m.uniforms.uTime.value,7);
  assert.ok(a.water.every(w=>w.material.uniforms.uTime.value===7));
  assert.equal(m.uniforms.uLightLevel.value,.42);assert.equal(m.uniforms.uPixelRatio.value,1.5);
  assert.equal(o.userData.visualAuthority,'CANDIDATE_NOT_APPROVED');
  assert.equal(o.userData.sourceLandmark,'waterfall');assert.equal(o.userData.navigable,false);
  assert.deepEqual(o.userData.routeIds,[]);assert.equal(a.worldMutationAllowed,false);
  assert.equal(JSON.stringify(atlas),source);assert.equal(JSON.stringify(bindings),before);
 }finally{a.dispose();}
});
