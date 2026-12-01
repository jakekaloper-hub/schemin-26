import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import * as THREE from '../vendor/three.module.js';
import {buildRegionalAssets} from '../regional-assets.mjs';
import {batchStaticGeometry} from '../three-world.mjs';
const source=JSON.parse(readFileSync(new URL('../../../../world/data/locations.json',import.meta.url),'utf8'));
const ids=['LOC-TDS-WATERFALL-TEMPLE','LOC-MUD-DOGS-SWAMP','LOC-COUNTRY-CLUB-JACKSON'];
const bindings=ids.map(id=>{const p=source.locations.find(e=>e.id===id);return {id,anchor:[p.abstract_position[0],0,p.abstract_position[1]],canonStatus:p.canon_status,landmarks:p.persistent_landmarks};});
const snapshot=JSON.stringify(bindings);
const build=()=>buildRegionalAssets(THREE,bindings,()=>2);
const swamp=a=>a.locations.find(l=>l.id===ids[1]).group;
const stems=a=>swamp(a).children.filter(o=>o.userData.wetlandPart==='trunk');
test('Existing cypress trunks retain exact inherited geometry, placement and authority',()=>{
 const a=build();try{
  assert.equal(stems(a).length,14);
  for(const o of stems(a)){
   const i=o.userData.wetlandStand,h=3.3+(i%3)*.9,r=3.8+(i%4)*1.5;
   const old=new THREE.CylinderGeometry(.20,.45,h,16,6),p=old.getAttribute('position');
   for(let k=0;k<p.count;k++){
    const x=p.getX(k),y=p.getY(k),z=p.getZ(k);if(Math.hypot(x,z)<.000001)continue;
    const ang=Math.atan2(z,x),lower=(h*.5-y)/h;
    const f=.93+.055*Math.sin(ang*7+i*.37+y*.15)*(.50+.50*lower)+.014*Math.sin(ang*13-i*.23+y*.47);
    p.setXYZ(k,x*f,y,z*f);
   }
   assert.deepEqual(o.geometry.getAttribute('position').array,p.array);old.dispose();
   assert.deepEqual(o.position.toArray(),[Math.cos(i*2.4)*r,.12+h/2,Math.sin(i*2.4)*r]);
   assert.equal(o.userData.visualAuthority,'CANDIDATE_NOT_APPROVED');
  }
  assert.equal(a.worldMutationAllowed,false);assert.equal(JSON.stringify(bindings),snapshot);
 }finally{a.dispose();}
});
test('Bark colors are bounded, repeatable, seam-continuous and retain the original swamp batch',()=>{
 const a=build(),b=build();try{
  const root=swamp(a),g=stems(a),other=stems(b),m=g[0].material;
  assert.equal(m.vertexColors,true);assert.equal(m.color.getHexString(),'665340');
  let min=1,max=0,count=0;
  for(let i=0;i<g.length;i++){
   const o=g[i],c=o.geometry.getAttribute('color'),p=o.geometry.getAttribute('position');
   assert.equal(o.material,m);assert.equal(c.count,p.count);assert.deepEqual(c.array,other[i].geometry.getAttribute('color').array);
   for(let j=0;j<c.count;j++){
    const v=[c.getX(j),c.getY(j),c.getZ(j)];assert.ok(v.every(x=>Number.isFinite(x)&&x>=.60&&x<=1));
    min=Math.min(min,v[1]);max=Math.max(max,v[1]);count++;
   }
   for(let row=0;row<=6;row++)for(let k=0;k<3;k++)assert.ok(Math.abs(c.array[(row*17)*3+k]-c.array[(row*17+16)*3+k])<1e-6);
  }
  assert.ok(max-min>.20);assert.ok(count>2000);
  const members=root.children.filter(o=>o.material===m);assert.ok(members.length>14);
  for(const o of members.filter(o=>o.userData.wetlandPart!=='trunk'))assert.ok(o.geometry.getAttribute('color').array.every(x=>x===1));
  for(const l of a.locations.filter(l=>l.id!==ids[1]))assert.ok(l.group.children.every(o=>o.material!==m));
  const oldGroups=new Set(members.map(o=>JSON.stringify([o.castShadow,o.receiveShadow]))).size;
  const batch=batchStaticGeometry(THREE,root);assert.equal(root.children.filter(o=>o.material===m).length,oldGroups);
  batch.geometries.forEach(x=>x.dispose());
  a.tick(3,{globalCalm:true,storm:0});assert.ok(a.water.every(w=>w.material.uniforms.uTime.value===3));
  a.tick(5,{globalCalm:true,paused:true});assert.ok(a.water.every(w=>w.material.uniforms.uTime.value===3));
 }finally{a.dispose();b.dispose();}
});
