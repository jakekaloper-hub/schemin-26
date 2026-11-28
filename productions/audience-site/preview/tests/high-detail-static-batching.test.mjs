import test from 'node:test';
import assert from 'node:assert/strict';
import {batchStaticGeometry} from '../three-world.mjs';

// Geometry protocol fixture: the regression targets JavaScript buffer copying,
// not a GPU or a claimed new environment asset.
class Geometry {
 constructor(attributes={}){this.attributes=attributes;this.disposed=false;}
 clone(){return new Geometry(Object.fromEntries(Object.entries(this.attributes).map(([name,a])=>[name,{array:a.array.slice(),itemSize:a.itemSize}])));}
 applyMatrix4(matrix){const a=this.attributes.position.array;for(let i=0;i<a.length;i+=3)a[i]+=matrix.x;return this;}
 setAttribute(name,value){this.attributes[name]=value;}
 getAttribute(name){return this.attributes[name];}
 computeBoundingSphere(){}
 dispose(){this.disposed=true;}
}
class Mesh {
 constructor(geometry,material){Object.assign(this,{geometry,material,isMesh:true,matrix:{x:0},castShadow:true,receiveShadow:false,renderOrder:0,userData:{}});}
 updateMatrix(){}
}
const THREE={BufferGeometry:Geometry,Mesh,Float32BufferAttribute:class{constructor(array,itemSize){this.array=new Float32Array(array);this.itemSize=itemSize;}}};
function makeMesh(count,offset,material){
 const attributes={};
 for(const [name,size] of [['position',3],['normal',3],['uv',2],['color',3]]){
  const array=new Float32Array(count*size);
  for(let i=0;i<array.length;i++)array[i]=((i%257)-128)/256+offset;
  attributes[name]={array,itemSize:size};
 }
 const mesh=new Mesh(new Geometry(attributes),material);mesh.name='candidate-'+offset;mesh.matrix.x=offset;return mesh;
}
function verifyBatch(counts){
 const material={uuid:'candidate',vertexColors:true};
 const children=counts.map((count,i)=>makeMesh(count,i+1,material));
 const root={children:[...children],add(o){this.children.push(o);},remove(o){this.children.splice(this.children.indexOf(o),1);}};
 const {geometries}=batchStaticGeometry(THREE,root);
 assert.equal(geometries.length,1);assert.equal(root.children.length,1);
 const batch=root.children[0];assert.equal(batch.material,material);assert.equal(batch.castShadow,true);assert.equal(batch.receiveShadow,false);
 assert.deepEqual(batch.userData.compiledFrom,children.map(o=>o.name));
 for(const [name,size] of [['position',3],['normal',3],['uv',2],['color',3]]){
  const a=batch.geometry.getAttribute(name);assert.equal(a.itemSize,size);assert.equal(a.array.length,counts.reduce((s,n)=>s+n,0)*size);
  let offset=0;
  for(const child of children){const source=child.geometry.getAttribute(name).array;
   for(let i=0;i<source.length;i++)assert.equal(a.array[offset+i],Math.fround(source[i]+(name==='position'&&i%3===0?child.matrix.x:0)));
   offset+=source.length;
  }
 }
 assert.ok(children.every(o=>!o.geometry.disposed));
}
test('small batches retain complete attributes and source ownership',()=>verifyBatch([3,6]));
test('high-detail candidate batches exceed argument-count ceilings without losing vertex data',()=>verifyBatch([90000,3]));
