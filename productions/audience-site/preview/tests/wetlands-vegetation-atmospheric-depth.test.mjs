import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.module.js';
import {buildRegionalAssets} from '../regional-assets.mjs';

const names=['Candidate wetland emergent vegetation','Candidate Mud Dogs canopy fringe','Candidate Mud Dogs waterline stems','Candidate Mud Dogs floating foliage'];
const binding={id:'LOC-MUD-DOGS-SWAMP',anchor:[42,0,16],canonStatus:'PERMANENT_CANON'};
const build=()=>buildRegionalAssets(THREE,[binding],()=>2);
const plants=a=>names.map(name=>a.locations[0].group.getObjectByName(name).material);

test('all four existing animated wetland vegetation materials receive native scene fog at displaced positions',()=>{
 const a=build();
 try{
  for(const m of plants(a)){
   assert.equal(m.fog,true);
   for(const key of Object.keys(THREE.UniformsLib.fog))assert.ok(m.uniforms[key],key);
   assert.match(m.vertexShader,/^\s*#include <fog_pars_vertex>\s*$/m);
   assert.match(m.vertexShader,/vec4 mvPosition=modelViewMatrix\*vec4\(p,1\.\);\s*gl_Position=projectionMatrix\*mvPosition;\s*#include <fog_vertex>/);
   assert.match(m.fragmentShader,/^\s*#include <fog_pars_fragment>\s*$/m);
   assert.match(m.fragmentShader,/gl_FragColor\.rgb\*=\.45\+\.55\*clamp\(uLightLevel,0\.,1\.\);[\s\S]*#include <tonemapping_fragment>\s*#include <colorspace_fragment>\s*#include <fog_fragment>/);
   assert.match(m.fragmentShader,/gl_FragColor=vec4\([^;]+,1\.\);/);
   assert.equal(m.depthWrite,true);
   assert.doesNotMatch(m.vertexShader+m.fragmentShader,/\buStorm\b|\buWeather\b/);
  }
 }finally{a.dispose();}
});

test('fog uniforms remain isolated while vegetation retains shared instance illumination',()=>{
 const a=build(),b=build();
 try{
  const m=plants(a),n=plants(b),all=[...m,...n];
  assert.equal(new Set(all.map(x=>x.uniforms.fogColor)).size,8);
  assert.equal(new Set(all.map(x=>x.uniforms.fogColor.value)).size,8);
  assert.equal(new Set(all.map(x=>x.uniforms.fogDensity)).size,8);
  const original=m[1].uniforms.fogDensity.value;
  m[0].uniforms.fogDensity.value=.0018;
  assert.equal(m[1].uniforms.fogDensity.value,original);
  for(const x of m)assert.equal(x.uniforms.uLightLevel,m[0].uniforms.uLightLevel);
  assert.notEqual(m[0].uniforms.uLightLevel,n[0].uniforms.uLightLevel);
 }finally{a.dispose();b.dispose();}
});

test('fog is optical only; calm ordinary vegetation and water motion remain synchronized with explicit pause',()=>{
 const a=build(),before=JSON.stringify(binding);
 try{
  assert.match(THREE.ShaderChunk.fog_vertex,/vFogDepth = - mvPosition\.z/);
  assert.match(THREE.ShaderChunk.fog_fragment,/gl_FragColor\.rgb\s*=\s*mix/);
  assert.doesNotMatch(THREE.ShaderChunk.fog_fragment,/gl_FragColor\.a\s*=/);
  a.tick(3,{storm:0});a.setAmbientLight(.24);a.tick(7,{storm:0});
  for(const m of plants(a)){assert.equal(m.uniforms.uTime.value,7);assert.equal(m.uniforms.uLightLevel.value,.24);}
  for(const w of a.water)assert.equal(w.material.uniforms.uTime.value,7);
  a.tick(20,{storm:0,paused:true});a.setAmbientLight(.62);
  for(const m of plants(a)){assert.equal(m.uniforms.uTime.value,7);assert.equal(m.uniforms.uLightLevel.value,.62);}
  for(const w of a.water)assert.equal(w.material.uniforms.uTime.value,7);
  assert.equal(JSON.stringify(binding),before);
  assert.equal(a.worldMutationAllowed,false);
 }finally{a.dispose();}
});
