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
const greens=a=>a.locations.find(l=>l.id===ids[2]).group.children.filter(o=>o.name==='Candidate Jackson sculpted course grass');
test('Three source-bound golf discs retain exact geometry, transform, state and material identity',()=>{
 const a=build(),g=greens(a);
 try{
  assert.equal(g.length,3);assert.ok(bindings[2].landmarks.includes('golf grounds'));
  assert.equal(new Set(g.map(o=>o.material)).size,1);
  for(let j=0;j<g.length;j++){
   const o=g[j],p=o.geometry.getAttribute('position');
   assert.equal(p.count,211);assert.deepEqual(o.position.toArray(),[-4+j*4,.02,7.5+(j%2)]);
   assert.deepEqual(o.scale.toArray(),[2.7,1.8,1]);assert.equal(o.rotation.x,-Math.PI/2);
   assert.equal(o.material.color.getHexString(),'648c43');assert.equal(o.userData.visualAuthority,'CANDIDATE_NOT_APPROVED');
   assert.equal(o.userData.sourceLandmark,'golf grounds');assert.deepEqual(o.userData.routeIds,[]);
   assert.deepEqual(o.userData.principalCharacters,[]);assert.equal(o.userData.navigable,false);
   assert.deepEqual([p.getX(0),p.getY(0),p.getZ(0)],[0,0,0]);
   for(let r=1;r<=7;r++)for(let k=0;k<30;k++){
    const i=1+(r-1)*30+k,rad=r/7,ang=k*Math.PI*2/30,x=rad*Math.cos(ang),y=rad*Math.sin(ang);
    const z=(.028*Math.sin(x*2.9+j*.41)+.015*Math.cos(y*3.7-j*.59))*(1-rad*rad)**2;
    assert.deepEqual([p.getX(i),p.getY(i),p.getZ(i)],[Math.fround(x),Math.fround(y),Math.fround(z)]);
   }
  }
  assert.equal(a.worldMutationAllowed,false);assert.equal(JSON.stringify(bindings),snapshot);
 }finally{a.dispose();}
});
test('Bounded deterministic turf shading is continuous at the original perimeter and stays in one opaque batch',()=>{
 const a=build(),b=build(),g=greens(a),h=greens(b);
 try{
  let min=1,max=0,samples=0;
  for(let j=0;j<g.length;j++){
   const o=g[j],p=o.geometry.getAttribute('position'),c=o.geometry.getAttribute('color');
   assert.equal(o.material.vertexColors,true);assert.equal(o.material.transparent,false);
   assert.equal(c.count,p.count);assert.deepEqual(c.array,h[j].geometry.getAttribute('color').array);
   for(let i=0;i<c.count;i++){
    const values=[c.getX(i),c.getY(i),c.getZ(i)];
    assert.ok(values.every(v=>Number.isFinite(v)&&v>=.70&&v<=1));
    min=Math.min(min,c.getY(i));max=Math.max(max,c.getY(i));samples++;
    if(i>=181)assert.deepEqual(values,[1,1,1],'perimeter stays neutral');
   }
  }
  assert.equal(samples,633);assert.ok(max-min>.16,'visible broad reflectance variation');
  const root=a.locations[2].group;const material=g[0].material;
  assert.equal(root.children.filter(o=>o.material===material).length,3,'exclusive material');
  const result=batchStaticGeometry(THREE,root);
  const batched=root.children.filter(o=>o.material===material);
  assert.equal(batched.length,1);assert.equal(batched[0].geometry.getAttribute('color').count,batched[0].geometry.getAttribute('position').count);
  result.geometries.forEach(x=>x.dispose());
  a.tick(3,{globalCalm:true,storm:0});assert.ok(a.water.every(w=>w.material.uniforms.uTime.value===3));
  a.tick(5,{globalCalm:true,paused:true});assert.ok(a.water.every(w=>w.material.uniforms.uTime.value===3));
 }finally{a.dispose();b.dispose();}
});
