import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import * as THREE from '../vendor/three.module.js';
import {buildRegionalAssets} from '../regional-assets.mjs';

const names=['Candidate wetland emergent vegetation','Candidate Mud Dogs canopy fringe','Candidate Mud Dogs waterline stems','Candidate Mud Dogs floating foliage'];
const build=()=>buildRegionalAssets(THREE,[{id:'LOC-MUD-DOGS-SWAMP',anchor:[42,0,16],canonStatus:'PERMANENT_CANON'}],()=>2);
const plants=a=>names.map(name=>a.locations[0].group.getObjectByName(name).material);

test('all four inherited animated plants share bounded RGB-only Eastern illumination',()=>{
 const a=build();
 try{
  const m=plants(a),light=m[0].uniforms.uLightLevel;
  assert.equal(light?.value,1);
  for(const p of m){
   assert.equal(p.uniforms.uLightLevel,light);
   assert.match(p.fragmentShader,/uniform float uLightLevel;/);
   assert.match(p.fragmentShader,/gl_FragColor\.rgb\*=\.45\+\.55\*clamp\(uLightLevel,0\.,1\.\);/);
   assert.doesNotMatch(p.vertexShader,/uLightLevel|uStorm|uWeather/);
   assert.match(p.fragmentShader,/gl_FragColor=vec4\([^;]+,1\.\);/);
   assert.equal(p.depthWrite,true);
  }
  const b=build();
  try{assert.notEqual(plants(b)[0].uniforms.uLightLevel,light);}finally{b.dispose();}
 }finally{a.dispose();}
});

test('night and dawn update illumination even while explicit pause freezes ordinary motion',()=>{
 const a=build();
 try{
  const m=plants(a),water=a.water.find(w=>w.kind==='swamp').material;
  a.tick(3,{storm:0});
  a.setAmbientLight(.24);
  a.tick(7,{storm:0});
  for(const p of m){assert.equal(p.uniforms.uLightLevel.value,.24);assert.equal(p.uniforms.uTime.value,7);}
  assert.equal(water.uniforms.uTime.value,7);
  a.tick(20,{paused:true,storm:0});
  a.setAmbientLight(.62);
  for(const p of m){assert.equal(p.uniforms.uLightLevel.value,.62);assert.equal(p.uniforms.uTime.value,7);}
  assert.equal(water.uniforms.uTime.value,7);
  assert.equal(water.uniforms.uLightLevel.value,1,'water retains its existing separate light binding');
  a.setAmbientLight(1);
  a.tick(21,{storm:0});
  for(const p of m){assert.equal(p.uniforms.uLightLevel.value,1);assert.equal(p.uniforms.uTime.value,21);}
  assert.equal(water.uniforms.uTime.value,21);
 }finally{a.dispose();}
});

test('enhanced renderer updates vegetation from the shared light independently of pause or weather',()=>{
 const source=readFileSync(new URL('../three-world.mjs',import.meta.url),'utf8');
 assert.match(source,/if\(!paused\)lastTime=time;regional\.tick\(lastTime,\{paused\}\);/);
 assert.match(source,/regional\.setAmbientLight\?\.\(strength\);\s*atlasSites\?\.setAmbientLight\?\.\(strength\);\s*for\(const w of regional\.water\)w\.material\.uniforms\.uLightLevel\.value=strength;/);
});
