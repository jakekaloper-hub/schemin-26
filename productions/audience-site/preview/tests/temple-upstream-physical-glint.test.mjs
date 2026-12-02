import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const source=readFileSync(new URL('../regional-assets.mjs',import.meta.url),'utf8');

test('upstream glint follows the existing physical crest without changing the river envelope',()=>{
 const vertex=source.slice(source.indexOf('if(uRiver>.5){'),source.indexOf('if(uPlunge>.5){'));
 const start=source.indexOf('}else if(uRiver>.5){'),end=source.indexOf('}else if(uPond>.5){',start);
 const frag=source.slice(start,end);
 assert.ok(vertex.includes('riverPhase=sin(uv.y*26.-uTime*1.9+sin(uv.x*8.)*.35)'));
 assert.ok(frag.includes('riverPhysicalCoordinate=vUv.y*26.-uTime*1.9+sin(vUv.x*8.)*.35'));
 assert.ok(frag.includes('fwidth(riverPhysicalCoordinate)'));
 assert.ok(frag.includes('runGlint=max(runGlint,.34*riverPhysicalGlint)'));
 assert.ok(frag.includes('riverInterior=1.-smoothstep(.72,.96,length((vUv-vec2(.5))*2.))'));
 assert.ok(frag.includes('fwidth(runCoordinate)'));
 assert.ok(!/uStorm|uWeather/.test(frag));
});
test('controlled local footprint estimates retain fine glints and moving medium-distance crests',()=>{
 const smooth=(a,b,x)=>{const k=Math.max(0,Math.min(1,(x-a)/(b-a)));return k*k*(3-2*k);};
 const gain=x=>1-smooth(.35,1.15,x);
 // Local linearized derivatives in UV coordinates, not measured GPU derivatives.
 const sample=(u,v,t,step)=>{
  const old=Math.max(0,Math.sin((v-t*.023)*44+Math.sin(u*11)*1.15))**11
    *gain(step*(44+Math.abs(12.65*Math.cos(u*11))));
  const broad=Math.max(0,Math.sin(v*26-t*1.9+Math.sin(u*8)*.35))**2
    *gain(step*(26+Math.abs(2.8*Math.cos(u*8))));
  const hold=1-smooth(.72,.96,Math.hypot((u-.5)*2,(v-.5)*2));
  return [old*hold,Math.max(old,.34*broad)*hold];
 };
 let total=0,extra=0,peak=0,motion=0;
 for(let i=0;i<=24;i++)for(let j=0;j<=24;j++)for(let k=0;k<12;k++){
  const u=i/24,v=j/24,t=k*.37;
  const near=sample(u,v,t,.002),medium=sample(u,v,t,.031),far=sample(u,v,t,.06);
  assert.ok(near[1]>=near[0]&&near[1]<=1);
  assert.ok(medium[1]>=medium[0]&&medium[1]<=.340001);
  assert.equal(far[1],0);
  if(Math.hypot((u-.5)*2,(v-.5)*2)>=.96)assert.equal(medium[1],0);
  total++;
  if(medium[1]>medium[0]+.001)extra++;
  peak=Math.max(peak,medium[1]);
  motion=Math.max(motion,Math.abs(medium[1]-sample(u,v,t+.43,.031)[1]));
 }
 assert.ok(extra>1000);assert.ok(peak>.08);assert.ok(motion>.05);
 console.log(JSON.stringify({total,extra,peak,motion}));
});
