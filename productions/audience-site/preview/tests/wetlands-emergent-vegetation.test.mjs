import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import * as THREE from '../vendor/three.module.js';
import {buildRegionalAssets} from '../regional-assets.mjs';

const bindings=[
 {id:'LOC-TDS-WATERFALL-TEMPLE',anchor:[32,0,29],canonStatus:'PERMANENT_CANON'},
 {id:'LOC-MUD-DOGS-SWAMP',anchor:[42,0,16],canonStatus:'PERMANENT_CANON'},
 {id:'LOC-COUNTRY-CLUB-JACKSON',anchor:[57,0,24],canonStatus:'PERMANENT_CANON'},
];
const build=()=>buildRegionalAssets(THREE,bindings,()=>2);
const vegetation=(assets)=>assets.locations.find(x=>x.id==='LOC-MUD-DOGS-SWAMP').group.getObjectByName('Candidate wetland emergent vegetation');

test('wetland bank has a bounded, varied, single-draw emergent vegetation candidate outside the water ellipse',()=>{
 const assets=build();
 const foliage=vegetation(assets);
 assert.ok(foliage?.isMesh,'source-defined Mud Dogs Swamp needs distinct emergent vegetation');
 assert.equal(foliage.userData.visualAuthority,'CANDIDATE_NOT_APPROVED');
 assert.deepEqual(foliage.userData.sourceEnvironment,['cypress-like wetlands','raised ground']);
 assert.ok(foliage.material.isShaderMaterial,'wind bending must remain a GPU animation, not hundreds of CPU-updated meshes');
 assert.ok(foliage.material.vertexShader.includes('uTime'),'foliage needs independently advancing animated geometry');
 const p=foliage.geometry.getAttribute('position');
 const s=foliage.geometry.getAttribute('aSway');
 assert.ok(p.count>=900,`expected many independently shaped blades, got ${p.count}`);
 assert.equal(s.count,p.count);
 const heights=new Set();
 for(let i=0;i<p.count;i++){
  const r=Math.hypot(p.getX(i)/10.5,p.getZ(i)/8.2);
  assert.ok(r>=1.06&&r<=1.25,`marsh vegetation intrudes into source water ellipse or extends too far: ${r}`);
  assert.ok(p.getY(i)>=.16&&p.getY(i)<=2.3);
  assert.ok(s.getY(i)>=0&&s.getY(i)<=1);
  if(s.getY(i)===1)heights.add(p.getY(i).toFixed(2));
 }
 assert.ok(heights.size>=12,'height/profile must not be a repeated flat silhouette');
 const angles=[];for(let i=0;i<p.count;i++)if(s.getY(i)===0&&i%3===0){
  const a=(Math.atan2(p.getZ(i)/8.2,p.getX(i)/10.5)+Math.PI*2)%(Math.PI*2);angles.push(a);
 }
 angles.sort((a,b)=>a-b);
 const gaps=angles.slice(1).map((v,i)=>v-angles[i]);gaps.push(angles[0]+Math.PI*2-angles.at(-1));
 assert.ok(Math.max(...gaps)>.14,'bank vegetation must grow in patches with open intervals, not a perfect luminous fence');
 const color=foliage.geometry.getAttribute('aTint');
 let maxLum=0;for(let i=0;i<color.count;i++)maxLum=Math.max(maxLum,(color.getX(i)+color.getY(i)+color.getZ(i))/3);
 assert.ok(maxLum<.33,'wetland blades must remain muted, not bright white or gold around the bank');
 assets.dispose();
});

test('emergent vegetation is limited to Mud Dogs Swamp and does not modify world or neighboring locations',()=>{
 const before=JSON.stringify(bindings);
 const assets=build();
 assert.equal(assets.worldMutationAllowed,false);
 assert.deepEqual(assets.principalCharacters,[]);
 assert.deepEqual(assets.locations.map(x=>x.id),bindings.map(x=>x.id));
 for(const location of assets.locations.filter(x=>x.id!=='LOC-MUD-DOGS-SWAMP')){
  assert.equal(location.group.getObjectByName('Candidate wetland emergent vegetation'),undefined);
 }
 assert.equal(JSON.stringify(bindings),before);
 assets.dispose();
});

test('marsh motion follows environmental clock but pauses; ordinary swamp water remains active during global calm',()=>{
 const assets=build();
 const m=vegetation(assets)?.material;
 assert.ok(m?.uniforms?.uTime);
 const water=assets.water.find(w=>w.kind==='swamp');
 assets.tick(1,{storm:0});assert.equal(m.uniforms.uTime.value,1);assert.equal(water.material.uniforms.uTime.value,1);
 assets.tick(3,{storm:0});assert.equal(m.uniforms.uTime.value,3);assert.equal(water.material.uniforms.uTime.value,3);
 assets.tick(9,{storm:0,paused:true});assert.equal(m.uniforms.uTime.value,3);assert.equal(water.material.uniforms.uTime.value,3);
 assets.dispose();
});

// Numerical reconstruction of the inherited five triangles per animated blade.
function foldedBladeReliefChecks(source, check){
 const block=source.slice(source.indexOf("  function wetlandEmergentVegetation("),source.indexOf("  function wetlandRaisedGround("));
 const wired=["vBladePosition=p;","dFdx(vBladePosition),bladeDy=dFdy(vBladePosition)","cross(bladeDx/max(length(bladeDx),1.e-20),bladeDy/max(length(bladeDy),1.e-20))","if(bladeArea>.00001)","bladeRelief=.82+.18*abs(dot(bladeFace/bladeArea,normalize(vec3(.55,.78,.30))))","vTint*(.78+.16*vHeight)*bladeRelief"].every(x=>block.includes(x));
 check("actual displaced facet wiring",wired);
 check("inherited geometry, ambient motion and light",["const bladesPerTuft=4,tufts=96;","geo.boundingSphere.radius+=.24;","p.x+=flutter*aSway.y*.16;p.z+=flutter*aSway.y*.07;","ambientMotion.push(m);","gl_FragColor.rgb*=.45+.55*clamp(uLightLevel,0.,1.);","#include <fog_fragment>"].every(x=>block.includes(x))&&!/uStorm|uWeather/.test(block));
 const dot=(a,b)=>a.reduce((v,x,i)=>v+x*b[i],0),sub=(a,b)=>a.map((x,i)=>x-b[i]),mul=(a,k)=>a.map(x=>x*k),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],norm=a=>mul(a,1/Math.max(Math.hypot(...a),1e-20));
 const light=norm([.55,.78,.30]);
 function gain(a,b){if(!wired)return 1;const f=cross(norm(a),norm(b)),area=Math.hypot(...f);return area>.00001?.82+.18*Math.abs(dot(mul(f,1/area),light)):1;}
 let min=1,max=0,dynamic=0,foldContrast=0,scaleError=0,windingError=0,cases=0;
 for(let i=0;i<96;i++)for(let j=0;j<4;j++){
  const patch=Math.floor(i/6),within=i%6,a=patch/16*Math.PI*2+(within-2.5)*.033+Math.sin(i*7.17)*.009;
  const r=1.105+.067*(.5+.5*Math.sin(i*2.19)),x=Math.cos(a)*10.5*r,z=Math.sin(a)*8.2*r,y=.175+.042*(.5+.5*Math.sin(a*9.));
  const phase=i*2.399+j*2.04,b=a+j*2.094+Math.sin(i*.82)*.25,dx=Math.cos(b),dz=Math.sin(b),h=.38+((i*13+j*7)%19)*.043,width=.047+(i+j*3)%5*.012;
  const tipX=x+Math.sin(b*2.+i)*.10,tipZ=z+Math.cos(b*2.+i)*.07,mx=(x+tipX)*.5,mz=(z+tipZ)*.5,my=y+h*.5,fold=.018+.004*((i+j)%5),half=width*.5;
  const p=[[x-dx*width,y,z-dz*width],[x+dx*width,y,z+dz*width],[mx-dx*half,my,mz-dz*half],[mx+dx*half,my,mz+dz*half],[mx-dz*fold,my,mz+dx*fold],[tipX,y+h,tipZ]];
  const weights=[0,0,.5,.5,.5,1],faces=[[0,2,4],[0,4,1],[1,4,3],[2,5,4],[4,5,3]];
  let first;
  for(let t=0;t<12;t++){
   const flutter=Math.sin(t*.77+phase)+.32*Math.sin(t*1.29+phase*1.41),v=p.map((q,k)=>[q[0]+flutter*weights[k]*.16,q[1],q[2]+flutter*weights[k]*.07]);
   const values=faces.map(([a,b,c])=>{const e=sub(v[b],v[a]),f=sub(v[c],v[a]),g=gain(e,f);min=Math.min(min,g);max=Math.max(max,g);scaleError=Math.max(scaleError,Math.abs(g-gain(mul(e,1e-5),mul(f,1e5))));windingError=Math.max(windingError,Math.abs(g-gain(f,e)));cases++;return g;});
   foldContrast=Math.max(foldContrast,Math.abs(values[0]-values[2]));
   if(!first)first=values;else dynamic=Math.max(dynamic,...values.map((g,k)=>Math.abs(g-first[k])));
  }
 }
 check("bounded relief",min>=.82-1e-12&&max<=1+1e-12&&cases===23040);
 check("visible modeled fold contrast",foldContrast>.05);
 check("animated face lighting",dynamic>.02);
 check("scale and reversed winding invariant",scaleError<1e-11&&windingError<1e-11);
 check("neutral degenerate fallback",gain([0,0,0],[1,0,0])===1&&gain([1,0,0],[2,0,0])===1);
 return {cases,min,max,dynamic,foldContrast,scaleError,windingError};
}

test('folded marsh blades shade actual animated faces with bounded two-sided relief',()=>{
 const assets=build();
 try{
  const m=vegetation(assets).material;
  // The exact renderer function also contains the retained geometry/clock invariants.
  const source=readFileSync(new URL('../regional-assets.mjs',import.meta.url),'utf8');
  assert.match(m.vertexShader,/vBladePosition=p;/);
  assert.match(m.fragmentShader,/dFdx\(vBladePosition\)/);
  foldedBladeReliefChecks(source,(name,pass)=>assert.ok(pass,name));
 }finally{assets.dispose();}
});
