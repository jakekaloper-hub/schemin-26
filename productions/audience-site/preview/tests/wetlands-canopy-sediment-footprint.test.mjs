import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const source=readFileSync(new URL('../regional-assets.mjs',import.meta.url),'utf8');
const smooth=(lo,hi,x)=>{const t=Math.max(0,Math.min(1,(x-lo)/(hi-lo)));return t*t*(3-2*t);};
const mix=(a,b,t)=>a+(b-a)*t;
function evaluate(source,dx,dy,t,x,y,width){
 const s=source.indexOf('}else if(uWetland>.5){');
 const e=source.indexOf('}else if(uRiver>.5){',s);
 const wet=source.slice(s,e);
 const sed=wet.slice(wet.indexOf('float sediment='),wet.indexOf('vec3 waterTint'));
 const canopy=wet.slice(wet.indexOf('float wateryBreakup='),wet.indexOf('canopyShade=max'));
 return new Function('delta','wetlandUv','uTime','sin','cos','max','mix','smoothstep','fwidth',
  (sed+canopy).replace(/\bfloat\b/g,'let')+'\nreturn [sediment,wateryBreakup];')(
  {x:dx,y:dy},{x,y},t,Math.sin,Math.cos,Math.max,mix,smooth,width);
}
test('footprint filters bind to existing wetland-only tint and shade composition',()=>{
 const wet=source.slice(source.indexOf('}else if(uWetland>.5){'),source.indexOf('}else if(uRiver>.5){',source.indexOf('}else if(uWetland>.5){')));
 for(const s of ['fwidth(sedimentPhase)','fwidth(canopySum)','fwidth(canopyDifference)','sediment*.13','canopyShade=max(canopyShade,canopyFade*(.66+.34*wateryBreakup))','contactTint*=1.-.072*canopyShade*bankFade','wetlandUv = vUv - uFlow * uTime'])assert.ok(wet.includes(s),s);
 assert.ok(!/uStorm|uWeather|uGlobalCalm/.test(wet));
});
test('actual shader scalar expressions preserve resolved motion and coarse mean',()=>{
 let nearMean=0,coarseMean=0,sedMean=0;
 const n=64;
 for(let i=0;i<n;i++)for(let j=0;j<n;j++){
  const a=2*Math.PI*(i+.5)/n,b=2*Math.PI*(j+.5)/n,t=2.7;
  const dx=(a+t*.27)/3.8,dy=(b-t*.21)/4.4,x=a/10,y=0;
  const near=evaluate(source,dx,dy,t,x,y,()=>.1),far=evaluate(source,dx,dy,t,x,y,()=>2);
  assert.ok(Math.abs(near[0]-(.5+.5*Math.sin(a)))<1e-12);
  assert.ok(Math.abs(near[1]-(.5+.5*Math.sin(a)*Math.sin(b)))<1e-12);
  assert.ok(Math.abs(far[0]-.5)<1e-12&&Math.abs(far[1]-.5)<1e-12);
  nearMean+=near[1];coarseMean+=far[1];sedMean+=near[0];
 }
 for(const m of [nearMean,coarseMean,sedMean])assert.ok(Math.abs(m/(n*n)-.5)<1e-12);
 const a=evaluate(source,.4,1.4,2,.3,.2,()=>.1),b=evaluate(source,.4,1.4,12,.3-.012*10,.2+.009*10,()=>.1);
 assert.ok(Math.abs(a[0]-b[0])>.001&&Math.abs(a[1]-b[1])>.001);
});
test('actual scalar shader retains either resolved diagonal under oblique footprints and stays bounded',()=>{
 for(const a of [.3,.8,1.2,2.1,3.4])for(const b of [.13,.44,1.6,2.8]){
  const x=.01,y=0,dx=a/3.8,dy=b/4.4;
  const width=(sum,diff)=>p=>Math.abs(p-(a+b))<1e-10?sum:Math.abs(p-(a-b))<1e-10?diff:.1;
  const g=(s,d)=>evaluate(source,dx,dy,0,x,y,width(s,d))[1];
  assert.ok(Math.abs(g(2,.1)-(.5+.25*Math.cos(a-b)))<1e-12);
  assert.ok(Math.abs(g(.1,2)-(.5-.25*Math.cos(a+b)))<1e-12);
  for(const s of [.1,.6,.9,2])for(const d of [.1,.6,.9,2]){
   const v=g(s,d);assert.ok(v>=-1e-12&&v<=1+1e-12);
   const shade=1-.072*(.66+.34*v);assert.ok(shade>=.928-1e-12&&shade<=1);
  }
 }
});
