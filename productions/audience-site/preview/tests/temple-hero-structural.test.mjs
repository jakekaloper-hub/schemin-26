import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.module.js';
import {buildRegionalAssets} from '../regional-assets.mjs';
import {batchStaticGeometry} from '../three-world.mjs';
const ids=['LOC-TDS-WATERFALL-TEMPLE','LOC-MUD-DOGS-SWAMP','LOC-COUNTRY-CLUB-JACKSON'];
const bindings=ids.map((id,i)=>({id,anchor:[i*40,0,10],canonStatus:'PERMANENT_CANON'}));
const group=(a,i=0)=>a.locations[i].group;
const parts=a=>group(a).children.filter(o=>o.userData.heroStructuralCandidate);
const build=hero=>buildRegionalAssets(THREE,bindings,()=>2,{templeHero:hero});
test('opt-in structural batch replaces only Temple cliffs, preserves source identity and ordinary water',()=>{
 const before=JSON.stringify(bindings),a=build(false),b=build(true);
 assert.equal(parts(a).length,0);assert.equal(parts(b).length,4);
 assert.equal(group(a).children.filter(o=>o.name==='Candidate Temple cliff strata relief').length,3);
 assert.equal(group(b).children.filter(o=>o.name==='Candidate Temple cliff strata relief').length,0);
 assert.deepEqual(b.locations.map(l=>l.id),ids);
 for(let i=0;i<3;i++)assert.deepEqual(group(a,i).position.toArray(),group(b,i).position.toArray());
 for(let i=1;i<3;i++)assert.deepEqual(group(a,i).children.map(o=>o.name),group(b,i).children.map(o=>o.name));
 assert.deepEqual(a.water.map(w=>w.kind),b.water.map(w=>w.kind));
 b.tick(2,{globalCalm:true});assert.ok(b.water.every(w=>w.material.uniforms.uTime.value===2));
 b.tick(5,{paused:true});assert.ok(b.water.every(w=>w.material.uniforms.uTime.value===2));
 assert.equal(b.worldMutationAllowed,false);assert.equal(JSON.stringify(bindings),before);
 a.dispose();b.dispose();
});
test('structural geometry is deterministic, finite, bounded and batchable; bank faces upward',()=>{
 const a=build(true),b=build(true),c=parts(a),d=parts(b);
 let triangles=0;
 for(let i=0;i<c.length;i++){
  const o=c[i],g=o.geometry,p=g.attributes.position;
  assert.deepEqual(p.array,d[i].geometry.attributes.position.array);
  assert.ok([...p.array,...g.attributes.normal.array,...g.attributes.color.array].every(Number.isFinite));
  assert.equal(p.count,g.attributes.color.count);assert.equal(p.count,g.attributes.uv.count);
  assert.equal(o.userData.visualAuthority,'CANDIDATE_NOT_APPROVED');assert.equal(o.userData.navigable,false);
  assert.deepEqual(o.userData.routeIds,[]);assert.deepEqual(o.userData.principalCharacters,[]);
  triangles+=g.index.count/3;
 }
 assert.ok(triangles>30000&&triangles<50000);
 const cliff=c[0].geometry.attributes.position;
 for(let i=0;i<cliff.count;i++)if(cliff.getX(i)>-7.15&&cliff.getX(i)<-4.45)assert.ok(cliff.getZ(i)<=1.61001);
 const bank=c[1].geometry.attributes.normal;assert.ok(bank.getY(100)>0);
 const batched=batchStaticGeometry(THREE,group(a));
 assert.ok(batched.geometries.length>0);
 assert.equal(group(a).children.filter(o=>o.userData.compiledFrom?.some(n=>n.startsWith('Temple hero'))).length,3);
 batched.geometries.forEach(g=>g.dispose());a.dispose();b.dispose();
});
