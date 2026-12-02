import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.module.js';
import {buildRegionalAssets} from '../regional-assets.mjs';

const source=[
  {id:'LOC-TDS-WATERFALL-TEMPLE',anchor:[12,0,27],canonStatus:'PERMANENT_CANON',landmarks:['waterfall']},
  {id:'LOC-MUD-DOGS-SWAMP',anchor:[38,0,14],canonStatus:'PERMANENT_CANON'},
  {id:'LOC-COUNTRY-CLUB-JACKSON',anchor:[52,0,19],canonStatus:'PERMANENT_CANON'}
];
const build=()=>buildRegionalAssets(THREE,source,()=>2);
const crest=(radial,time,phase)=>{
  const progress=(time*.19+phase)%1;
  const azimuth=.6;
  const envelope=Math.sin(Math.PI*radial);
  const pulse=.70+.30*Math.sin(azimuth*7-time*.42+phase*Math.PI*2);
  return .033*envelope*pulse*(1-progress)**1.6;
};
const birthRamp=progress=>{const t=Math.max(0,Math.min(1,progress/.12));return t*t*(3-2*t);};
const edgeRamp=crown=>{const t=Math.max(0,Math.min(1,crown/.70710678));return t*t*(3-2*t);};
const alpha=(radial,time,phase,azimuth)=>{
  const progress=(time*.19+phase)%1;
  const crown=Math.sin(Math.PI*radial);
  const foam=.5+.5*Math.sin(azimuth*9-time*.56+phase*Math.PI*2);
  return .43*birthRamp(progress)*(1-progress)**1.5*(.30+.70*foam**1.5)*(.24+.76*crown)*edgeRamp(crown);
};

test('four inherited landing rings have one bounded physically subdivided crest each',()=>{
  const before=JSON.stringify(source),a=build();
  assert.deepEqual(a.locations.map(x=>x.id),source.map(x=>x.id));
  const rings=a.water.filter(w=>w.kind==='landing-ripple');
  assert.equal(rings.length,4);
  assert.equal(new Set(rings.map(w=>w.material.uniforms.uPhase.value)).size,4);
  assert.deepEqual(rings.map(w=>w.material.uniforms.uPhase.value),[0,.25,.5,.75]);
  for(const [i,w] of rings.entries()){
    const [x,y,z]=w.mesh.position.toArray();
    assert.ok(Math.abs(x+5.8)<1e-10&&Math.abs(y-(.40+i*.008))<1e-10&&Math.abs(z-2.7)<1e-10);
  }
  for(const w of rings){
    const g=w.mesh.geometry,p=g.getAttribute('position');
    assert.equal(g.type,'RingGeometry');
    assert.equal(g.parameters.innerRadius,.89);
    assert.equal(g.parameters.outerRadius,1);
    assert.equal(g.parameters.thetaSegments,48);
    assert.equal(g.parameters.phiSegments,4);
    assert.equal(p.count,245);
    assert.equal(g.index.count,1152);
    assert.equal(w.mesh.rotation.x,-Math.PI/2);
    assert.equal(w.mesh.castShadow,false);
    for(let i=0;i<p.count;i++){
      assert.ok(Math.abs(p.getZ(i))<1e-10);
      assert.ok(Math.abs(Math.hypot(p.getX(i),p.getY(i)))>=.89-1e-6);
      assert.ok(Math.hypot(p.getX(i),p.getY(i))<=1+1e-6);
    }
    assert.match(w.material.vertexShader,/p\.z\+=\.033\*crest\*pulse\*pow\(1\.-progress,1\.6\)/);
    assert.match(w.material.vertexShader,/p\.xy\*=\.55\+progress\*2\.65/);
    assert.match(w.material.vertexShader,/float crest=sin\(radial\*3\.14159265\)/);
    assert.match(w.material.vertexShader,/vFade=smoothstep\(0\.,\.12,progress\)\*pow\(1\.-progress,1\.5\)/);
    assert.match(w.material.fragmentShader,/float feather=\(\.24\+\.76\*vCrest\)\*smoothstep\(0\.,\.70710678,vCrest\)/);
    assert.match(w.material.fragmentShader,/float alpha=\.43\*vFade\*broken\*feather/);
    assert.equal(w.material.depthWrite,false);
  }
  assert.equal(a.water.length,10);
  assert.equal(a.worldMutationAllowed,false);
  assert.deepEqual(a.principalCharacters,[]);
  assert.equal(JSON.stringify(source),before);
  a.dispose();a.dispose();
});

test('reconstructed GLSL crest moves in ordinary time, vanishes at both original edges, and foam fades without overshoot',()=>{
  for(const phase of [0,.25,.5,.75])for(const time of [0,.13,1.9,3.7]){
    assert.ok(Math.abs(crest(0,time,phase))<1e-10);
    assert.ok(Math.abs(crest(1,time,phase))<1e-10);
    assert.ok(crest(.5,time,phase)>0);
    for(const r of [0,.25,.5,.75,1])for(const angle of [-2.3,0,1.1,Math.PI]){
      const y=crest(r,time,phase),opacity=alpha(r,time,phase,angle);
      assert.ok(Number.isFinite(y)&&y>=0&&y<=.033001);
      assert.ok(Number.isFinite(opacity)&&opacity>=0&&opacity<=.430001);
    }
  }
  assert.ok(Math.abs(crest(.5,.13,.25)-crest(.5,1.9,.25))>.001);
  assert.ok(Math.abs(alpha(.5,.13,.25,0)-alpha(.5,1.9,.25,0))>.001);
  const a=build(),b=build();
  assert.deepEqual(a.water.filter(w=>w.kind==='landing-ripple').map(w=>w.material.vertexShader),
    b.water.filter(w=>w.kind==='landing-ripple').map(w=>w.material.vertexShader));
  assert.deepEqual(a.water.filter(w=>w.kind==='landing-ripple').map(w=>w.material.fragmentShader),
    b.water.filter(w=>w.kind==='landing-ripple').map(w=>w.material.fragmentShader));
  a.dispose();b.dispose();
});

test('landing ripples and all ordinary water continue through synthetic global calm, pause and disposal',()=>{
  const before=JSON.stringify(source),a=build(),rings=a.water.filter(w=>w.kind==='landing-ripple');
  const kinds=a.water.map(w=>w.kind);
  assert.deepEqual(kinds,['river','waterfall','landing-ripple','landing-ripple','landing-ripple','landing-ripple','pool','swamp','channel','pond']);
  const unchangedCounts=a.locations.map(l=>l.group.children.length);
  a.tick(2,{storm:0,weatherMode:'GLOBAL_CALM'});
  assert.ok(a.water.every(w=>w.material.uniforms.uTime.value===2));
  a.tick(7.5,{storm:0,weatherMode:'GLOBAL_CALM'});
  assert.ok(a.water.every(w=>w.material.uniforms.uTime.value===7.5));
  a.tick(17,{paused:true,storm:0});
  assert.ok(a.water.every(w=>w.material.uniforms.uTime.value===7.5));
  assert.deepEqual(a.locations.map(l=>l.group.children.length),unchangedCounts);
  assert.equal(JSON.stringify(source),before);
  const ringGeo=rings[0].mesh.geometry;
  let disposed=0,original=ringGeo.dispose.bind(ringGeo);
  ringGeo.dispose=()=>{disposed++;original();};
  a.dispose();a.dispose();
  assert.equal(disposed,1);
});

test('landing foam is continuous at each phase wrap and reaches the original opacity after the brief birth ramp',()=>{
  const a=build();
  try{
    const rings=a.water.filter(w=>w.kind==='landing-ripple');
    for(const {material} of rings){
      const phase=material.uniforms.uPhase.value;
      const wrap=(2-phase)/.19;
      const epsilon=1e-6/.19;
      for(const radial of [0,.25,.5,.75,1])for(const azimuth of [-2.3,0,1.1,Math.PI]){
        const before=alpha(radial,wrap-epsilon,phase,azimuth);
        const after=alpha(radial,wrap+epsilon,phase,azimuth);
        assert.ok(before<1e-8&&after<1e-8,'opacity must approach zero from both sides of recycling');
      }
    }
    assert.equal(birthRamp(0),0);
    assert.equal(birthRamp(.06),.5);
    assert.equal(birthRamp(.12),1);
    for(const progress of [.12,.25,.5,.75,.99])assert.equal(birthRamp(progress),1);
    assert.ok(alpha(.5,.2/.19,0,0)>.01,'existing foam remains visible after emission');
  }finally{a.dispose();}
});

test('landing foam fades to transparent at both physical radial boundaries without dimming the central crest',()=>{
  const a=build();
  try{
    for(const {material} of a.water.filter(w=>w.kind==='landing-ripple')){
      assert.match(material.fragmentShader,/smoothstep\(0\.,\.70710678,vCrest\)/);
      const phase=material.uniforms.uPhase.value;
      for(const time of [.7,1.3,2.9,4.1])for(const angle of [-2.3,0,1.1,Math.PI]){
        assert.ok(alpha(0,time,phase,angle)<1e-10);
        assert.ok(alpha(1,time,phase,angle)<1e-10);
        assert.ok(alpha(.0001,time,phase,angle)<1e-6);
        assert.ok(alpha(.9999,time,phase,angle)<1e-6);
      }
    }
    // The inherited four radial subdivisions interpolate the vertex crest.
    const samples=Array.from({length:5},(_,i)=>Math.sin(Math.PI*i/4));
    let previous=0;
    for(let i=0;i<=1000;i++){
      const r=i/1000,j=Math.min(3,Math.floor(r*4)),f=r*4-j;
      const crown=samples[j]*(1-f)+samples[j+1]*f;
      const original=.24+.76*crown,filtered=original*edgeRamp(crown);
      assert.ok(filtered>=0&&filtered<=original);
      if(r>=.25&&r<=.75)assert.equal(filtered,original);
      if(r<=.5)assert.ok(filtered>=previous-1e-12);
      previous=filtered;
    }
  }finally{a.dispose();}
});

test('landing-ring foam uses a seam-safe angular footprint and retains resolved detail',()=>{
  const a=build();
  try{
    for(const {material} of a.water.filter(w=>w.kind==='landing-ripple')){
      const v=material.vertexShader,f=material.fragmentShader;
      assert.ok(v.includes('vRingDirection=normalize(position.xy)'));
      for(const s of [
        'vec2 ringDirection=normalize(vRingDirection)',
        'vec2 ringTangent=vec2(-ringDirection.y,ringDirection.x)',
        'float foamFootprint=9.*(abs(dot(ringTangent,dFdx(ringDirection)))',
        '+abs(dot(ringTangent,dFdy(ringDirection))))',
        'float foamFilter=smoothstep(.35,1.15,foamFootprint)',
        'float broken=.30+.70*mix(pow(vFoam,1.5),.40882256,foamFilter)',
        'float foamTint=mix(vFoam,.5,foamFilter)',
        '*vCrest*foamTint'
      ])assert.ok(f.includes(s),s);
      assert.doesNotMatch(f,/fwidth\(vFoam\)|\buStorm\b|\buWeather\b/);
    }
  }finally{a.dispose();}
  const smooth=(w)=>{const t=Math.max(0,Math.min(1,(w-.35)/.8));return t*t*(3-2*t);};
  const mean=.40882256;
  let sum=0,closeMin=1,closeMax=0,count=0;
  const delta=9*2*Math.PI/48;
  for(let i=0;i<512;i++){
    const phase=2*Math.PI*(i+.5)/512;
    const a=.5+.5*Math.sin(phase),b=.5+.5*Math.sin(phase+delta);
    for(let j=0;j<128;j++){
      const t=(j+.5)/128,v=a*(1-t)+b*t,raw=v**1.5;
      sum+=raw;count++;
      const at=w=>raw*(1-smooth(w))+mean*smooth(w);
      assert.equal(at(.1),raw);
      assert.equal(at(2),mean);
      closeMin=Math.min(closeMin,at(.1));closeMax=Math.max(closeMax,at(.1));
      for(const w of [.35,.6,.9,1.15])assert.ok(at(w)>=0&&at(w)<=1);
    }
  }
  assert.ok(Math.abs(sum/count-mean)<1e-5,'periodic mean matches inherited interpolation');
  assert.ok(closeMax-closeMin>.9,'resolved foam still has moving contrast');
  // The direction derivative stays finite on either side of atan's branch cut.
  const width=(angle,step)=>{
    const dx=[Math.cos(angle+step)-Math.cos(angle),Math.sin(angle+step)-Math.sin(angle)];
    return 9*Math.abs(-Math.sin(angle)*dx[0]+Math.cos(angle)*dx[1]);
  };
  for(const theta of [-Math.PI-1e-5,-Math.PI+1e-5,0,Math.PI-1e-5,Math.PI+1e-5])
    assert.ok(Math.abs(width(theta,.02)-9*Math.sin(.02))<1e-12);
});

const ringCross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const ringDot=(a,b)=>a.reduce((sum,x,i)=>sum+x*b[i],0);
const ringClamp=(x,max=1)=>Math.max(0,Math.min(max,x));
const ringNormal=(dx,dy)=>{
  const area=Math.max(Math.hypot(...dx)*Math.hypot(...dy),1e-24);
  const face=ringCross(dx,dy).map(x=>x/area),size=Math.hypot(...face);
  return size>.00001?face.map(x=>x/size):[0,1,0];
};
const ringFacet=(dx,dy,eye,crown)=>{
  const n=ringNormal(dx,dy),slope=ringClamp((1-ringClamp(Math.abs(n[1])))*12,.32);
  const grazing=(1-ringClamp(Math.abs(ringDot(n,eye))))**2;
  return slope*(.35+.65*grazing)*crown;
};

test('physical landing-ring crest shades from displaced world tangents, preserving alpha and existing water clock',()=>{
  const a=build();
  try{
    for(const {material} of a.water.filter(w=>w.kind==='landing-ripple')){
      const v=material.vertexShader,f=material.fragmentShader;
      assert.ok(v.includes('vRingWorld=(modelMatrix*vec4(p,1.)).xyz'));
      for(const s of [
        'vec3 ringDx=dFdx(vRingWorld),ringDy=dFdy(vRingWorld)',
        'float ringArea=max(length(ringDx)*length(ringDy),1e-24)',
        'vec3 ringFace=cross(ringDx,ringDy)/ringArea',
        'ringFaceSize>.00001?ringFace/ringFaceSize:vec3(0.,1.,0.)',
        'vec3 ringEye=normalize(cameraPosition-vRingWorld)',
        'float ringSlope=clamp((1.-clamp(abs(ringNormal.y),0.,1.))*12.,0.,.32)',
        'float ringGrazing=pow(1.-clamp(abs(dot(ringNormal,ringEye)),0.,1.),2.)',
        'float ringFacet=ringSlope*(.35+.65*ringGrazing)*vCrest',
        'tint=clamp(tint+vec3(.055,.075,.062)*ringFacet,0.,1.)',
        'float alpha=.43*vFade*broken*feather',
        'gl_FragColor=vec4(tint,alpha)'
      ])assert.ok(f.includes(s),s);
      assert.doesNotMatch(f,/\buStorm\b|\buWeather\b/);
    }
    a.tick(3,{storm:0,weatherMode:'GLOBAL_CALM'});
    assert.ok(a.water.every(w=>w.material.uniforms.uTime.value===3));
  }finally{a.dispose();}
});

test('landing crest facet is scale-invariant, two-sided, finite and zero on flat or radial-edge water',()=>{
  const eye=[0,1,0],a=[1,.27,0],b=[0,-.18,1];
  const reference=ringFacet(a,b,eye,.75);
  assert.ok(reference>0);
  for(const s of [1e-6,1e-3,1,10,100])for(const t of [1e-6,.001,1,100]){
    const dx=a.map(x=>x*s),dy=b.map(x=>x*t);
    assert.ok(Math.abs(ringFacet(dx,dy,eye,.75)-reference)<1e-12);
    assert.ok(Math.abs(ringFacet(dy,dx,eye,.75)-reference)<1e-12);
  }
  assert.equal(ringFacet([1,0,0],[0,0,1],eye,1),0);
  assert.equal(ringFacet([0,0,0],[0,0,1],eye,1),0);
  assert.equal(ringFacet([1,0,0],[2,1e-8,0],eye,1),0);
  assert.equal(ringFacet(a,b,eye,0),0);
  const normal=ringNormal(a,b);
  const side=[normal[1],-normal[0],0],len=Math.hypot(...side);
  assert.ok(ringFacet(a,b,side.map(x=>x/len),.75)>reference);
  for(let i=0;i<=1000;i++){
    const tilt=i/1000*2,theta=i*.37,view=[Math.cos(theta),Math.sin(theta),0];
    const gain=ringFacet([1,tilt,0],[0,-tilt/2,1],view,Math.sin(Math.PI*i/1000));
    assert.ok(Number.isFinite(gain)&&gain>=0&&gain<=.32);
    assert.ok(.075*gain<=.024000000001);
  }
});

test('landing-ring crest and foam preserve angular motion at exact cardinal axes',()=>{
 const a=build();
 try{
  for(const {material} of a.water.filter(w=>w.kind==='landing-ripple')){
   const v=material.vertexShader;
   assert.match(v,/float azimuth=wetlandPolarAngle\(position\.y,position\.x\)/);
   const m=v.match(/float wetlandPolarAngle\(float y,float x\)\{([\s\S]*?)\}/);
   assert.ok(m);
   const angle=new Function('y','x','sign','atan',m[1]);
   const strict=(y,x)=>x===0?NaN:Math.atan2(y,x);
   const phase=material.uniforms.uPhase.value;
   for(const [y,x] of [[.89,0],[-.89,0],[1,0],[-1,0],[0,1],[0,-1]])for(const t of [0,.43,1.7,8.1]){
    const theta=angle(y,x,Math.sign,strict),expected=Math.atan2(y,x);
    assert.ok(Number.isFinite(theta)&&Math.abs(theta-expected)<1e-12);
    const pulse=.70+.30*Math.sin(theta*7-t*.42+phase*6.2831853);
    const foam=.5+.5*Math.sin(theta*9-t*.56+phase*6.2831853);
    assert.ok(pulse>=.399999&&pulse<=1.000001&&foam>=0&&foam<=1);
   }
  }
 }finally{a.dispose();}
});
