import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.module.js';
import {templeImmersionActive,templeImmersionGround,templeLandscapeGround,buildTempleImmersion} from '../three-world.mjs';
const id='LOC-TDS-WATERFALL-TEMPLE',anchor=[-36,4,42],cam={target:[-36,7,42],distance:25};
test('opt-in, selected source place and close camera alone enable the separate context',()=>{
 assert.equal(templeImmersionActive(true,id,cam,anchor),true);
 for(const args of [[false,id,cam,anchor],[true,null,cam,anchor],[true,'LOC-MUD-DOGS-SWAMP',cam,anchor],[true,id,{...cam,distance:80},anchor],[true,id,{...cam,target:[0,0,0]},anchor]])assert.equal(templeImmersionActive(...args),false);
});
test('local ground preserves exact inner sampler, blends finite relief without modifying source',()=>{
 for(const [x,z] of [[0,0],[3,4],[-6,3],[0,9]])assert.equal(templeImmersionGround(x,z,-.25),-.25);
 for(let x=-56;x<=56;x+=2)for(let z=-56;z<=56;z+=2)assert.ok(Number.isFinite(templeImmersionGround(x,z,2)));
 assert.equal(templeImmersionGround(20,20,-5),templeImmersionGround(20,20,5));
});
test('context has finite grounded assets, exact source anchor and shared animated material',()=>{
 const site=new THREE.Group();site.name=id;site.position.set(...anchor);
 const geo=new THREE.PlaneGeometry(),water=new THREE.ShaderMaterial({uniforms:{uTime:{value:0}}});site.add(new THREE.Mesh(geo,water));
 const a=buildTempleImmersion(THREE,site,()=>3.75,null,null);
 assert.equal(a.root.visible,false);assert.equal(site.parent,null);
 assert.deepEqual(a.anchor,anchor);assert.equal(a.root.userData.sourceLocationId,id);
 assert.deepEqual(a.root.userData.routeIds,[]);assert.ok(a.treeCount>200&&a.treeCount<430);
 const clone=a.root.children[1];assert.deepEqual(clone.position.toArray(),anchor);
 assert.equal(clone.children[0].material,water);assert.equal(clone.children[0].geometry,geo);
 water.uniforms.uTime.value=7;assert.equal(clone.children[0].material.uniforms.uTime.value,7);
 const terrain=a.root.children[0].children[0];assert.ok(terrain.geometry.attributes.position.array.every(Number.isFinite));
 assert.equal(a.ground(0,0),-.25);a.dispose();assert.equal(site.children.length,1);geo.dispose();water.dispose();
});

test('woodland candidate replaces near primitive crowns with reusable leaf and branch meshes',()=>{
 const site=new THREE.Group();site.name=id;site.position.set(...anchor);
 const baseline=buildTempleImmersion(THREE,site,()=>3.75,null,null);
 const candidate=buildTempleImmersion(THREE,site,()=>3.75,null,null,true);
 const branch=candidate.root.getObjectByName('Candidate woodland articulated trunks and branches');
 const leaf=candidate.root.getObjectByName('Candidate woodland folded leaf canopy');
 const rock=candidate.root.getObjectByName('Candidate woodland exposed rock clusters');
 assert.equal(baseline.treeCount,candidate.treeCount);
 assert.equal(baseline.root.getObjectByName(branch.name),undefined);
 assert.ok(branch.count>30&&branch.count<baseline.treeCount);
 assert.equal(branch.count,leaf.count);assert.ok(rock.count>30);
 assert.ok(leaf.geometry.attributes.position.count>5000);
 for(const mesh of [branch,leaf,rock]){
  assert.ok(mesh.geometry.attributes.position.array.every(Number.isFinite));
  assert.ok(mesh.instanceMatrix.array.every(Number.isFinite));
  assert.ok(mesh.castShadow&&mesh.receiveShadow);
 }
 assert.deepEqual(candidate.anchor,baseline.anchor);
 baseline.dispose();candidate.dispose();assert.equal(site.parent,null);
});

test('landscape option keeps core, adds continuous shoulders and grounded instanced understory without mutating shared source',()=>{
 const site=new THREE.Group();site.name=id;site.position.set(...anchor);
 for(let x=-6;x<=6;x++)for(let z=-6;z<=6;z++)assert.equal(templeLandscapeGround(x,z,-.25),templeImmersionGround(x,z,-.25));
 assert.ok(templeLandscapeGround(-13,-9,0)>templeImmersionGround(-13,-9,0)+3);
 const a=buildTempleImmersion(THREE,site,()=>3.75,null,null,true);
 const b=buildTempleImmersion(THREE,site,()=>3.75,null,null,true,true);
 const name='Candidate clustered three-dimensional woodland understory',m=b.root.getObjectByName(name);
 assert.equal(a.root.getObjectByName(name),undefined);
 assert.ok(m.count>200&&m.count<550);assert.deepEqual(b.anchor,a.anchor);
 const matrix=new THREE.Matrix4(),v=new THREE.Vector3();
 for(let i=0;i<m.count;i++){m.getMatrixAt(i,matrix);v.setFromMatrixPosition(matrix);assert.ok(Math.abs(v.y-b.ground(v.x,v.z)+.035)<.0001);assert.ok(Math.hypot(v.x,v.z)>=9.199);}
 assert.ok(m.geometry.attributes.position.array.every(Number.isFinite));
 assert.equal(site.parent,null);assert.deepEqual(b.root.userData.routeIds,[]);
 a.dispose();b.dispose();
});
