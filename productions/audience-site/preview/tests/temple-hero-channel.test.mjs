import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.module.js';
import {buildRegionalAssets} from '../regional-assets.mjs';
const ids=['LOC-TDS-WATERFALL-TEMPLE','LOC-MUD-DOGS-SWAMP','LOC-COUNTRY-CLUB-JACKSON'];
const bindings=ids.map((id,i)=>({id,anchor:[i*40,0,10],canonStatus:'PERMANENT_CANON'}));
const build=(templeHero,templeChannel)=>buildRegionalAssets(THREE,bindings,()=>2,{templeHero,templeChannel});
const river=a=>a.water.find(w=>w.kind==='river').mesh;
const pool=a=>a.water.find(w=>w.kind==='pool').mesh;
const near=(a,b,tol=1e-5)=>assert.ok(Math.abs(a-b)<tol,[a,b,tol].join(' '));
test('candidate channel meets inherited waterfall crest with downstream UV and aligned rocky banks',()=>{
 const a=build(true,true),r=river(a),p=r.geometry.attributes.position,uv=r.geometry.attributes.uv;
 assert.equal(r.name,'Temple hero continuous upstream water channel');
 assert.equal(p.count,49*17);
 r.updateMatrix();const last=p.count-17;
 const left=new THREE.Vector3().fromBufferAttribute(p,last).applyMatrix4(r.matrix);
 const right=new THREE.Vector3().fromBufferAttribute(p,p.count-1).applyMatrix4(r.matrix);
 near(left.x,-5.8-2.15/2);near(right.x,-5.8+2.15/2);near(left.y,7.2);near(left.z,1.8);
 near(right.y,7.2);near(right.z,1.8);near(uv.getY(last),1);near(uv.getY(0),0);
 const banks=a.locations[0].group.children.find(o=>o.name==='Temple hero contiguous rocky channel shoulders');
 assert.ok(banks.material.bumpMap);
 const bp=banks.geometry.attributes.position;
 for(let j=0;j<49;j++){
  near(bp.getX(j*7),p.getX(j*17)+.018);
  near(bp.getX(49*7+j*7),p.getX(j*17+16)-.018);
  near(bp.getZ(j*7),-p.getY(j*17));
  assert.ok(bp.getY(j*7)<7.2);
 }
 assert.ok([...p.array,...bp.array,...banks.geometry.attributes.normal.array].every(Number.isFinite));
 assert.deepEqual(banks.userData.routeIds,[]);assert.equal(banks.userData.visualAuthority,'CANDIDATE_NOT_APPROVED');
 a.dispose();
});
test('receiving-water perimeter and wider bank meet, inherited UVs and water behavior preserved',()=>{
 const a=build(true,false),b=build(true,true),p=pool(b).geometry.attributes.position,prev=pool(a).geometry.attributes.position;
 assert.deepEqual(pool(b).geometry.attributes.uv.array,pool(a).geometry.attributes.uv.array);
 assert.notDeepEqual(p.array,prev.array);
 const bank=b.locations[0].group.children.find(o=>o.name==='Temple hero scalloped plunge-bank shelves').geometry.attributes.position;
 for(let i=0;i<=72;i++){
   const x=(bank.getX(i*5)+5.8)/3.8,z=(bank.getZ(i*5)-3)/2.8,a=Math.atan2(z,x);
   const expected=.95+.065*Math.sin(a*3+.3)+.041*Math.sin(a*5-1.1)+.024*Math.cos(a*9)-.009;
   near(Math.hypot(x,z),expected);
   near(bank.getY(i*5),.275);
   assert.ok(bank.getY(i*5+4)<.03);
 }
 assert.deepEqual(a.water.map(w=>w.kind),b.water.map(w=>w.kind));
 for(let i=1;i<3;i++)assert.deepEqual(a.locations[i].group.children.map(o=>o.name),b.locations[i].group.children.map(o=>o.name));
 b.tick(8,{globalCalm:true});assert.ok(b.water.every(w=>w.material.uniforms.uTime.value===8));
 b.tick(12,{paused:true});assert.ok(b.water.every(w=>w.material.uniforms.uTime.value===8));
 assert.equal(b.worldMutationAllowed,false);a.dispose();b.dispose();
});
test('channel switch cannot affect default candidate or source bindings',()=>{
 const before=JSON.stringify(bindings),a=build(false,false),b=build(false,true),c=build(true,true),d=build(true,true);
 assert.deepEqual(river(a).geometry.attributes.position.array,river(b).geometry.attributes.position.array);
 assert.deepEqual(river(c).geometry.attributes.position.array,river(d).geometry.attributes.position.array);
 assert.deepEqual(c.locations.map(o=>o.id),ids);assert.equal(JSON.stringify(bindings),before);
 a.dispose();b.dispose();c.dispose();d.dispose();
});
