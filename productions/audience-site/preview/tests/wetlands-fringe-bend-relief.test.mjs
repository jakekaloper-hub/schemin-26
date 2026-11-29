import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const source=readFileSync(new URL('../regional-assets.mjs',import.meta.url),'utf8');

function sourceTest(source,assert){
 const s=source.slice(source.indexOf("  function wetlandCanopyFringe("),source.indexOf("  function wetlandWaterlineStems("));
 assert.ok(s.includes("sway.push(phase,t,length,phase,t,length);"));
 assert.ok(s.includes("Float32BufferAttribute(sway,3)"));
 assert.ok(s.includes("attribute vec3 aSway"));
 assert.ok(s.includes("float slope=2.*oscillation*aSway.y/aSway.z;"));
 assert.ok(s.includes("n.y+=slope*(n.x+.62*n.z);"));
 assert.ok(s.includes("vFringeNormal=normalize(n);"));
 assert.ok(s.includes("float fringeRelief=.80+.20*abs(dot(normalize(vFringeNormal),normalize(vec3(.55,.78,.30))));"));
 assert.ok(s.includes("uFoliage*(.94-.10*vLower)*fringeRelief"));
}

function invariantTest(source,assert){
 const s=source.slice(source.indexOf("  function wetlandCanopyFringe("),source.indexOf("  function wetlandWaterlineStems("));
 for(const a of ["length=1.08+.12*((k+2*i)%5)","tipWeight=aSway.y*aSway.y","p.x+=oscillation*tipWeight;","p.z+=oscillation*tipWeight*.62;","geo.boundingSphere.radius+=.22;","gl_FragColor.rgb*=.45+.55*clamp(uLightLevel,0.,1.);","#include <fog_fragment>","ambientMotion.push(fringeMaterial);","drawBudgetDelta:1"])assert.ok(s.includes(a),a);
 assert.ok(!/uStorm|uRain|uWeather|uWindSpeed/.test(s));
}

function numericalTest(assert){
 const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),norm=a=>{const l=Math.hypot(...a);return a.map(v=>v/l);};
 const light=norm([.55,.78,.30]);let maxError=0,oldError=0,min=1,max=0,cases=0;
 for(let i=0;i<14;i++)for(let k=0;k<4;k++)for(let plane=0;plane<2;plane++)for(let row=0;row<4;row++)for(let time=0;time<12;time++){
  const angle=k*Math.PI/2+i*.31+.18+plane*Math.PI/2+.37,dx=Math.cos(angle),dz=Math.sin(angle),length=1.08+.12*((k+2*i)%5),phase=i*1.17+k*2.399,t=row/3;
  const osc=.12*Math.sin(time*.62+phase)+.04*Math.sin(time*1.07+phase*1.57),slope=2*osc*t/length;
  const n=[-dz,0,dx],corrected=norm([n[0],n[1]+slope*(n[0]+.62*n[2]),n[2]]);
  const tangent=norm([-slope,1,-.62*slope]),width=[dx,0,dz];
  maxError=Math.max(maxError,Math.abs(dot(corrected,tangent)),Math.abs(dot(corrected,width)));
  oldError=Math.max(oldError,Math.abs(dot(n,tangent)));
  const relief=.80+.20*Math.abs(dot(corrected,light)),back=.80+.20*Math.abs(dot(corrected.map(v=>-v),light));
  assert.ok(relief>=.80-1e-12&&relief<=1+1e-12);assert.ok(Math.abs(back-relief)<1e-12);
  if(row===0)assert.ok(Math.abs(dot(corrected,n)-1)<1e-12);
  min=Math.min(min,relief);max=Math.max(max,relief);cases++;
 }
 assert.ok(maxError<1e-12);assert.ok(oldError>.15);assert.ok(max-min>.10);assert.ok(cases===5376);
 return {cases,maxError,oldError,min,max};
}

test('fringe shader consumes corrected two-sided normals',()=>sourceTest(source,assert));
test('fringe motion, native fog, light and draw contracts unchanged',()=>invariantTest(source,assert));
test('downward shear preserves tangent orthogonality and bounded two-sided relief',()=>numericalTest(assert));
