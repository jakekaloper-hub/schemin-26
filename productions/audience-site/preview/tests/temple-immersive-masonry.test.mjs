import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.module.js';
import {buildRegionalAssets} from '../regional-assets.mjs';
const bindings=[{id:'LOC-TDS-WATERFALL-TEMPLE',anchor:[0,0,0],canonStatus:'PERMANENT_CANON'},{id:'LOC-MUD-DOGS-SWAMP',anchor:[40,0,0],canonStatus:'PERMANENT_CANON'}];
const build=(flag,hero=true)=>buildRegionalAssets(THREE,bindings,()=>2,{templeHero:hero,templeChannel:hero,templeMasonry:flag});
const name='Temple candidate structural masonry courses',talus='Temple candidate grounded plunge-bank talus';
test('opt-in construction creates complete finite indexed meshes with local material and no authority',()=>{
 const a=build(false),b=build(true),g=b.locations[0].group;
 for(const label of [name,talus]){
  assert.equal(a.root.getObjectByName(label),undefined);
  const o=g.getObjectByName(label);assert.ok(o);const geo=o.geometry;
  assert.ok(geo.index.count>1000);
  for(const attr of ['position','normal','uv','color'])assert.ok(geo.attributes[attr].array.every(Number.isFinite));
  assert.equal(geo.attributes.normal.count,geo.attributes.position.count);
  assert.ok(geo.index.array.every(i=>i<geo.attributes.position.count));
  assert.ok(o.material.bumpMap);assert.deepEqual(o.userData.routeIds,[]);
  assert.equal(o.userData.visualAuthority,'CANDIDATE_NOT_APPROVED');
 }
 const cliff='Temple hero connected escarpment';
 assert.ok(g.getObjectByName(cliff).geometry.attributes.position.count>a.root.getObjectByName(cliff).geometry.attributes.position.count*4);
 assert.deepEqual(a.locations[0].group.position.toArray(),g.position.toArray());
 a.dispose();b.dispose();
});
test('water and other locations remain exact, option cannot activate alone, calm and pause retain semantics',()=>{
 const a=build(false),b=build(true),c=build(true,false),before=JSON.stringify(bindings);
 assert.equal(c.root.getObjectByName(name),undefined);
 assert.deepEqual(a.water.map(w=>w.kind),b.water.map(w=>w.kind));
 for(let i=0;i<a.water.length;i++)assert.deepEqual(a.water[i].mesh.geometry.attributes.position.array,b.water[i].mesh.geometry.attributes.position.array);
 assert.deepEqual(a.locations[1].group.children.map(o=>o.name),b.locations[1].group.children.map(o=>o.name));
 b.tick(8,{globalCalm:true});assert.ok(b.water.every(w=>w.material.uniforms.uTime.value===8));
 b.tick(12,{paused:true});assert.ok(b.water.every(w=>w.material.uniforms.uTime.value===8));
 assert.equal(JSON.stringify(bindings),before);assert.equal(b.worldMutationAllowed,false);
 a.dispose();b.dispose();c.dispose();
});
