import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.module.js';
import {buildRegionalAssets} from '../regional-assets.mjs';

const bindings=[
 {id:'LOC-COUNTRY-CLUB-JACKSON',anchor:[57,0,24],canonStatus:'PERMANENT_CANON',landmarks:['water hazards','clubhouse']},
 {id:'LOC-MUD-DOGS-SWAMP',anchor:[42,0,16],canonStatus:'PERMANENT_CANON',landmarks:['mud channels']},
 {id:'LOC-TDS-WATERFALL-TEMPLE',anchor:[32,0,29],canonStatus:'PERMANENT_CANON',landmarks:['waterfall']}
];

test('all regional water and landing ripples use native atmospheric depth on the displaced surface',()=>{
 const a=buildRegionalAssets(THREE,bindings,()=>2);
 try {
  assert.deepEqual([...new Set(a.water.map(w=>w.kind))].sort(),['channel','landing-ripple','pond','pool','river','swamp','waterfall']);
  assert.equal(a.water.filter(w=>w.kind==='landing-ripple').length,4);
  for(const {material:m} of a.water){
   assert.equal(m.fog,true);
   assert.equal(m.transparent,true);
   assert.equal(m.depthWrite,false);
   for(const name of Object.keys(THREE.UniformsLib.fog))assert.ok(m.uniforms[name],name);
   assert.match(m.vertexShader,/^\s*#include <fog_pars_vertex>\s*$/m);
   assert.match(m.vertexShader,/vec4 mvPosition=modelViewMatrix\*vec4\(p,1\.\);\s*gl_Position=projectionMatrix\*mvPosition;\s*#include <fog_vertex>/);
   assert.match(m.fragmentShader,/^\s*#include <fog_pars_fragment>\s*$/m);
   assert.match(m.fragmentShader,/gl_FragColor\.rgb\*=\s*\.45\+\.55\*clamp\(uLightLevel,0\.,1\.\);\s*#include <tonemapping_fragment>\s*#include <colorspace_fragment>\s*#include <fog_fragment>/);
   assert.doesNotMatch(m.vertexShader+m.fragmentShader,/\buStorm\b|\buWeather\b/);
  }
 }finally{a.dispose();}
});

test('regional fog uniform containers and colors are isolated across materials and instances',()=>{
 const a=buildRegionalAssets(THREE,bindings,()=>2),b=buildRegionalAssets(THREE,bindings,()=>2);
 try {
  const materials=[...a.water,...b.water].map(w=>w.material);
  assert.equal(new Set(materials.map(m=>m.uniforms.fogColor)).size,materials.length);
  assert.equal(new Set(materials.map(m=>m.uniforms.fogColor.value)).size,materials.length);
  assert.equal(new Set(materials.map(m=>m.uniforms.fogDensity)).size,materials.length);
  const old=materials[1].uniforms.fogDensity.value;
  materials[0].uniforms.fogDensity.value=.0018;
  assert.equal(materials[1].uniforms.fogDensity.value,old);
 }finally{a.dispose();b.dispose();}
});

test('native fog remains RGB-only, with ordinary calm water motion and explicit pause intact',()=>{
 const before=JSON.stringify(bindings),a=buildRegionalAssets(THREE,bindings,()=>2);
 try{
  assert.match(THREE.ShaderChunk.fog_vertex,/vFogDepth = - mvPosition\.z/);
  assert.match(THREE.ShaderChunk.fog_fragment,/fogDensity \* fogDensity \* vFogDepth \* vFogDepth/);
  assert.match(THREE.ShaderChunk.fog_fragment,/gl_FragColor\.rgb\s*=\s*mix/);
  assert.doesNotMatch(THREE.ShaderChunk.fog_fragment,/gl_FragColor\.a\s*=/);
  a.tick(3,{storm:0});a.tick(7,{storm:0});
  for(const w of a.water)assert.equal(w.material.uniforms.uTime.value,7);
  a.tick(12,{paused:true});
  for(const w of a.water)assert.equal(w.material.uniforms.uTime.value,7);
  assert.equal(JSON.stringify(bindings),before);
  assert.equal(a.worldMutationAllowed,false);
 }finally{a.dispose();}
});
