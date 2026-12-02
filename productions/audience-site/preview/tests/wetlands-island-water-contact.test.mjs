import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.module.js';
import {buildRegionalAssets} from '../regional-assets.mjs';

const bindings=[
  {id:'LOC-MUD-DOGS-SWAMP',anchor:[42,0,16],canonStatus:'PERMANENT_CANON'},
  {id:'LOC-TDS-WATERFALL-TEMPLE',anchor:[31,0,51],canonStatus:'PERMANENT_CANON'},
  {id:'LOC-COUNTRY-CLUB-JACKSON',anchor:[57,0,24],canonStatus:'PERMANENT_CANON'},
];
const islands=[[1,.1,1,4,1.2,3],[-6,.1,-3,3,.9,2.7],
  [6,.2,-4,3.5,1,2.8],[-4,.1,5,2.7,.8,2]];
const create=()=>buildRegionalAssets(THREE,bindings,()=>2);
const smooth=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t);};
function lapping(u,v,time,sites,broad=true){
  let lap=0;
  for(const site of sites){
    const dx=(u-site.x)/site.z,dy=(v-site.y)/site.w;
    const r=Math.hypot(dx,dy),band=smooth(.86,.97,r)*(1-smooth(1.04,1.22,r));
    const phase=r*24-time*1.85+Math.atan2(dy,dx)*2;
    const fine=Math.max(0,Math.sin(phase))**4;
    const wide=Math.max(0,Math.sin(phase-(r-1)*16))**2;
    lap=Math.max(lap,band*Math.max(fine,broad?.65*wide:0));
  }
  const hold=1-smooth(.65,.96,Math.hypot((u-.5)*2,(v-.5)*2));
  return .007*lap*hold;
}

test('exactly four existing relief island ellipses project into the original rotated swamp disk',()=>{
  const before=JSON.stringify(bindings),a=create();
  const w=a.water.find(x=>x.kind==='swamp'),u=w.material.uniforms;
  const relief=a.locations[0].group.getObjectByName('Candidate wetland raised-ground relief');
  assert.ok(relief);assert.equal(relief.userData.islandCount,4);
  assert.equal(u.uIslandSiteCount.value,4);
  assert.equal(u.uIslandSites.value.length,4);
  assert.equal(w.mesh.geometry.getAttribute('position').count,385);
  assert.equal(w.mesh.geometry.index.count,2160);
  assert.equal(w.mesh.rotation.x,-Math.PI/2);
  assert.deepEqual(w.mesh.position.toArray(),[0,.12,0]);
  assert.deepEqual(w.mesh.scale.toArray(),[10.5,8.2,1]);
  const sites=u.uIslandSites.value;
  sites.forEach((s,i)=>{
    const [x,,z,sx,,sz]=islands[i];
    assert.ok(Math.abs((s.x-.5)*21-x)<1e-10);
    assert.ok(Math.abs((.5-s.y)*16.4-z)<1e-10,
      'negative texture V matches the rotated swamp plane, including both Z signs');
    assert.ok(Math.abs(s.z*21-sx*.955)<1e-10);
    assert.ok(Math.abs(s.w*16.4-sz*.955)<1e-10);
  });
  for(const other of a.water.filter(x=>x.kind!=='swamp')){
    assert.equal(other.material.uniforms.uIslandSiteCount?.value??0,0,
      'other water kinds have no island-contact authority: '+other.kind);
  }
  assert.deepEqual(a.locations.map(x=>x.id),bindings.map(x=>x.id));
  assert.equal(JSON.stringify(bindings),before);
  assert.equal(a.worldMutationAllowed,false);assert.deepEqual(a.principalCharacters,[]);
  a.dispose();
});

test('existing water vertices carry small phase-synchronized island contact, with fixed outer boundary',()=>{
  const a=create(),w=a.water.find(x=>x.kind==='swamp');
  const vertex=w.material.vertexShader,fragment=w.material.fragmentShader;
  assert.match(vertex,/uniform float uIslandSiteCount;uniform vec4 uIslandSites\[4\]/);
  assert.match(fragment,/uniform float uIslandSiteCount;uniform vec4 uIslandSites\[4\]/);
  for(const shader of [vertex,fragment]){
    assert.match(shader,/for\(int i=0;i<4;i\+\+\)/);
    assert.match(shader,/contactBand=smoothstep\(\.86,\.97,islandRadius\)/);
    assert.match(shader,/islandRadius\*24\.-uTime\*1\.85\+wetlandPolarAngle\(delta\.y,delta\.x\)\*2\./);
    assert.doesNotMatch(shader,/\buStorm\b|\buWeather\b/i);
  }
  assert.match(vertex,/p\.z\+=\.007\*islandLap\*shoreHold/);
  assert.match(fragment,/islandSheen=vec3\(\.095,\.13,\.10\)\*\(islandLap\*\.30\*bankFade\)/);
  const uv=w.mesh.geometry.getAttribute('uv'),sites=w.material.uniforms.uIslandSites.value;
  let highest=0,delta=0;
  for(let i=0;i<uv.count;i++){
    const u=uv.getX(i),v=uv.getY(i);
    const a0=lapping(u,v,0,sites),a1=lapping(u,v,1.37,sites);
    assert.ok(Number.isFinite(a0)&&Number.isFinite(a1));
    assert.ok(a0>=0&&a0<=.00700001&&a1>=0&&a1<=.00700001);
    highest=Math.max(highest,a0,a1);delta=Math.max(delta,Math.abs(a1-a0));
    if(Math.hypot((u-.5)*2,(v-.5)*2)>=.96)assert.ok(a0<1e-12&&a1<1e-12);
  }
  assert.ok(highest>.004,'lapping displaces actual inherited water vertices');
  assert.ok(delta>.004,'lapping changes on ordinary environment time');
  assert.equal(lapping(.5,.5,0,[]),0,'zero island sites imply no effect');
  assert.equal(lapping(.99,.99,2,sites),0,'outside water cannot be displaced');
  a.dispose();
});

test('synthetic global calm keeps regular island/water motion; explicit pause and disposal remain effective',()=>{
  const before=JSON.stringify(bindings),a=create();
  const swamp=a.water.find(w=>w.kind==='swamp');
  a.tick(3,{storm:0});assert.equal(swamp.material.uniforms.uTime.value,3);
  a.tick(10,{storm:0});assert.equal(swamp.material.uniforms.uTime.value,10);
  a.tick(19,{storm:0,paused:true});assert.equal(swamp.material.uniforms.uTime.value,10);
  a.tick(20,{storm:0});assert.equal(swamp.material.uniforms.uTime.value,20);
  assert.equal(JSON.stringify(bindings),before);
  assert.equal(a.water.filter(w=>w.kind==='swamp').length,1);
  assert.equal(a.locations[0].group.userData.visualAuthority,'CANDIDATE_NOT_APPROVED');
  a.dispose();a.dispose();
});

test('Wetlands bank and island phases remain finite at exact polar axes and preserve resolved motion',()=>{
  const a=create();
  try {
    const swamp=a.water.find(w=>w.kind==='swamp');
    const {vertexShader:v,fragmentShader:f}=swamp.material;
    const pattern=/float wetlandPolarAngle\(float y,float x\)\{([\s\S]*?)\}/;
    const vm=v.match(pattern),fm=f.match(pattern);
    assert.ok(vm&&fm,'both shader stages include the same finite polar helper');
    assert.equal(vm[1],fm[1]);
    assert.match(v,/lapAngle=wetlandPolarAngle\(bankPoint\.y,bankPoint\.x\)/);
    assert.match(f,/bankAngle=wetlandPolarAngle\(vUv\.y-\.5,vUv\.x-\.5\)/);
    // Execute actual scalar helper with a conservative GLSL undefined-axis model.
    // This is a numeric regression, not a GPU shader compilation.
    const angle=new Function('y','x','sign','atan',vm[1]);
    const strictAtan=(y,x)=>x===0?NaN:Math.atan2(y,x);
    const resolve=(y,x)=>angle(y,x,Math.sign,strictAtan);
    for(const [y,x] of [[0,0],[1,0],[-1,0],[0,1],[0,-1]]){
      assert.ok(Number.isFinite(resolve(y,x)));
      assert.ok(Math.abs(resolve(y,x)-Math.atan2(y,x))<1e-12);
    }
    let moving=0;
    for(let i=0;i<128;i++)for(const r of [.01,.5,.9,1,1.2]){
      const theta=i*Math.PI/64,x=r*Math.cos(theta),y=r*Math.sin(theta);
      const actual=resolve(y,x),expected=Math.atan2(y,x);
      assert.ok(Math.abs(actual-expected)<1e-12);
      const wave=t=>Math.max(Math.sin(r*24-t*1.85+actual*2),0)**4;
      moving=Math.max(moving,Math.abs(wave(0)-wave(.7)));
    }
    assert.ok(moving>.5);
    const uv=swamp.mesh.geometry.getAttribute('uv');
    assert.equal(uv.getX(0),.5);assert.equal(uv.getY(0),.5);
    const bankMask=smooth(.76,.84,0)*(1-smooth(.94,.99,0));
    const islandMask=smooth(.86,.97,0)*(1-smooth(1.04,1.22,0));
    assert.equal(bankMask*Math.sin(resolve(0,0)),0);
    assert.equal(islandMask*Math.sin(resolve(0,0)),0);
  }finally{a.dispose();}
});

test('broader physical island crests reach more existing water vertices without expanding the contact band',()=>{
  const a=create();
  try{
    const w=a.water.find(w=>w.kind==='swamp');
    const uv=w.mesh.geometry.getAttribute('uv'),sites=w.material.uniforms.uIslandSites.value;
    assert.match(w.material.vertexShader,/broadLap=pow\(max\(sin\(lapPhase-\(islandRadius-1\.\)\*16\.\),0\.\),2\.\)/);
    assert.match(w.material.vertexShader,/islandLap=max\(islandLap,contactBand\*max\(fineLap,\.65\*broadLap\)\)/);
    assert.match(w.material.fragmentShader,/broadLapPhase=lapPhase-\(islandRadius-1\.\)\*16\./);
    assert.match(w.material.fragmentShader,/islandLap=max\(islandLap,contactBand\*max\(fineLap,\.32\*broadLap\)\)/);
    let baseline=0,candidate=0,samples=0,peak=0;
    for(let i=0;i<24;i++){
      const time=i*.37;a.tick(time,{storm:0});
      for(let j=0;j<uv.count;j++){
        const u=uv.getX(j),v=uv.getY(j);
        const old=lapping(u,v,time,sites,false),next=lapping(u,v,time,sites);
        assert.ok(Number.isFinite(next)&&next>=old&&next<=.007000001);
        if(Math.hypot((u-.5)*2,(v-.5)*2)>=.96)assert.equal(next,0);
        if(old>.0001)baseline++;if(next>.0001)candidate++;
        peak=Math.max(peak,next);samples++;
      }
    }
    assert.equal(samples,9240);
    assert.ok(candidate>=baseline*1.5,'physical crest coverage must improve by at least 50%');
    assert.equal(lapping(.5,.5,1,[]),0);
    // Isolate one artificial ellipse at the disk center; both sides of the
    // existing radial contact envelope must still be strictly stationary.
    const isolated=[{x:.5,y:.5,z:.1,w:.1}];
    for(const radius of [0,.85,1.23,2]){
      assert.equal(lapping(.5+radius*.1,.5,1,isolated),0);
    }
    console.log('ISLAND_BROAD_LAP_CPU',JSON.stringify({samples,baseline,candidate,peak}));
  }finally{a.dispose();}
});
