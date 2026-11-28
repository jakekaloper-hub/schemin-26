import test from 'node:test';
import assert from 'node:assert/strict';
import {batchStaticGeometry} from '../three-world.mjs';

// Minimal geometry protocol isolates production batching from GPU availability.
// The real Three.js landform integration is covered separately.
class Geometry {
 constructor(values=[0,0,0]){this.attributes={position:{array:values,itemSize:3},normal:{array:[0,1,0],itemSize:3}};this.disposed=false;}
 clone(){return new Geometry([...this.attributes.position.array]);}
 applyMatrix4(matrix){this.attributes.position.array[0]+=matrix.x;return this;}
 setAttribute(name,value){this.attributes[name]=value;}
 getAttribute(name){return this.attributes[name];}
 computeBoundingSphere(){}
 dispose(){this.disposed=true;}
}
class Mesh {
 constructor(geometry,material){this.geometry=geometry;this.material=material;this.isMesh=true;this.matrix={x:0};this.castShadow=false;this.receiveShadow=false;this.renderOrder=0;this.userData={};}
 updateMatrix(){}
}
const THREE={BufferGeometry:Geometry,Mesh,Float32BufferAttribute:class{constructor(array,itemSize){this.array=array;this.itemSize=itemSize;}}};
function fixture(policies){
 const material={uuid:'shared'},children=policies.map(([cast,receive],i)=>{
  const mesh=new Mesh(new Geometry(),material);mesh.castShadow=cast;mesh.receiveShadow=receive;mesh.matrix.x=i+1;return mesh;
 });
 const root={children:[...children],add(o){this.children.push(o);},remove(o){this.children.splice(this.children.indexOf(o),1);}};
 return {root,children,material};
}
test('same material but four shadow policies form distinct batches, retaining flags and transforms',()=>{
 const policies=[[false,false],[false,true],[true,false],[true,true],[false,true]];
 const {root,children,material}=fixture(policies),result=batchStaticGeometry(THREE,root);
 assert.equal(result.geometries.length,4);
 assert.equal(root.children.length,4);
 for(const [cast,receive] of policies.slice(0,4)){
  const matching=root.children.filter(b=>b.castShadow===cast&&b.receiveShadow===receive);
  assert.equal(matching.length,1);const batch=matching[0];
  assert.equal(batch.material,material);
  const expected=policies.flatMap((p,i)=>p[0]===cast&&p[1]===receive?[i+1]:[]);
  assert.deepEqual(Array.from(batch.geometry.attributes.position.array).filter((_,i)=>i%3===0),expected);
 }
 // Original geometry stays owned by its existing asset disposer.
 assert.ok(children.every(o=>!o.geometry.disposed&&!root.children.includes(o)));
});
test('equal policies still share one draw; shader and transparent materials are left untouched',()=>{
 const {root}=fixture([[true,true],[true,true]]);
 const animated=new Mesh(new Geometry(),{uuid:'shader',isShaderMaterial:true});
 const transparent=new Mesh(new Geometry(),{uuid:'glass',transparent:true});
 root.children.push(animated,transparent);
 const result=batchStaticGeometry(THREE,root);
 assert.equal(result.geometries.length,1);assert.equal(root.children.length,3);
 assert.ok(root.children.includes(animated)&&root.children.includes(transparent));
 assert.equal(animated.geometry.disposed,false);assert.equal(transparent.geometry.disposed,false);
 const batch=root.children.find(b=>b!==animated&&b!==transparent);
 assert.equal(batch.castShadow,true);assert.equal(batch.receiveShadow,true);
});
