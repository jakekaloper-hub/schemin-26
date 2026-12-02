import test from 'node:test';
import assert from 'node:assert/strict';
import {buildWorldGeometry,templeVisualRelief} from '../renderer.mjs';
const temple={id:'LOC-TDS-WATERFALL-TEMPLE',anchor:[-36,0,42]};
const swamp={id:'LOC-MUD-DOGS-SWAMP',anchor:[20,0,48]};
const ids=[temple.id,swamp.id];
const build=flag=>buildWorldGeometry(structuredClone([temple,swamp]),160,0,{skipLandmarkIds:ids,templeTerrain:flag});
test('local terrain supports inherited temple foundation and preserves crest and plunge water clearance',()=>{
 for(const x of [0,1,5.5])for(const z of [-4.3,-.8,2.7])assert.ok(Math.abs(templeVisualRelief(x,z,-1))<=.035);
 assert.ok(templeVisualRelief(-5.8,3,.8)<=.12);
 assert.ok(templeVisualRelief(-6.1,-7.35,0)>6);
 assert.ok(templeVisualRelief(-6.1,-5.65,0)<7.0);
 for(const [x,z] of [[0,12],[12,0],[-12,0],[30,30]])assert.equal(templeVisualRelief(x,z,-2),-2);
});
test('opt-in mesh is locally tessellated, finite, bounded and leaves original height and water intact',()=>{
 const a=build(false),b=build(true);
 assert.equal(a.terrainVertexCount,160*160*6);
 assert.ok(b.terrainVertexCount>a.terrainVertexCount);
 assert.ok(b.terrainVertexCount<a.terrainVertexCount*1.3);
 assert.equal(b.mesh.values.length,b.terrainVertexCount*9);
 assert.ok(b.mesh.values.every(Number.isFinite));
 assert.deepEqual(a.water.values,b.water.values);
 for(let x=-60;x<=0;x+=3)for(let z=20;z<=70;z+=3)assert.equal(a.height(x,z),b.height(x,z));
 const map=new Map(),v=b.mesh.values;
 for(let i=0;i<v.length;i+=9){
  const key=v[i].toFixed(6)+','+v[i+2].toFixed(6);
  if(map.has(key))assert.ok(Math.abs(map.get(key)-v[i+1])<1e-5,'shared terrain vertex mismatch');
  else map.set(key,v[i+1]);
 }
});
test('absent temple and disabled variant preserve the original world mesh',()=>{
 const a=buildWorldGeometry([structuredClone(swamp)],40,0,{skipLandmarkIds:ids});
 const b=buildWorldGeometry([structuredClone(swamp)],40,0,{skipLandmarkIds:ids,templeTerrain:true});
 assert.deepEqual(a.mesh.values,b.mesh.values);
});
test('terrain-aware ground cover stays opt-in and outside source-location bounds',async()=>{
 const THREE=await import('../vendor/three.module.js');
 const {buildRegionalAssets}=await import('../regional-assets.mjs');
 const sampler=(x,z)=>2+.01*(x+z);
 const a=buildRegionalAssets(THREE,[structuredClone(temple)],()=>2,{templeHero:true,templeChannel:true});
 const b=buildRegionalAssets(THREE,[structuredClone(temple)],()=>2,{templeHero:true,templeChannel:true,templeTerrain:true,visualGround:sampler});
 const name='Temple terrain-grounded layered understory',cover=b.root.getObjectByName(name);
 assert.equal(a.root.getObjectByName(name),undefined);
 assert.ok(cover.geometry.attributes.position.count>20000);
 assert.ok(cover.geometry.attributes.position.array.every(Number.isFinite));
 assert.equal(b.locations[0].group.getObjectByName(name),undefined);
 assert.deepEqual(b.locations[0].group.position.toArray(),a.locations[0].group.position.toArray());
 assert.deepEqual(cover.userData.routeIds,[]);
 assert.equal(b.worldMutationAllowed,false);
 a.dispose();b.dispose();
});
