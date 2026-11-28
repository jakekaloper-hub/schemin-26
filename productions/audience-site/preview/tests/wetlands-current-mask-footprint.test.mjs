import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

const source=readFileSync(new URL('../regional-assets.mjs',import.meta.url),'utf8');

const start=source.indexOf('}else if(uWetland>.5){');
const end=source.indexOf('}else if(uRiver>.5){',start);
const wetland=source.slice(start,end);
const scalar=wetland.slice(wetland.indexOf('float meander='),wetland.indexOf('// Local eddy')).replace(/\bfloat\b/g,'let');
const smooth=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t);};
const mix=(a,b,t)=>a+(b-a)*t;
const evaluate=new Function('wetlandUv','sin','pow','max','smoothstep','mix','fwidth',
 scalar+'\nreturn currentSheen;');
const phase=(x,y)=>y*17+Math.sin(x*13)*1.2;
const carrierPhase=(x,y)=>(x+Math.sin(y*10+Math.sin(x*6)*.5)*.024)*44+y*11+Math.sin(x*9)*.8;
const mask=(p)=>smooth(.45,.9,.5+.5*Math.sin(p));
const crest=(x,y)=>Math.max(Math.sin(carrierPhase(x,y)),0)**13;
const sample=(x,y,maskWidth,carrierWidth)=>evaluate({x,y},Math.sin,Math.pow,Math.max,smooth,mix,
 p=>Math.abs(p-phase(x,y))<1e-10?maskWidth:carrierWidth);
test('Current mask is independently footprint-filtered inside the wetland branch',()=>{
 assert.ok(start>=0&&end>start);
 assert.ok(wetland.includes('fwidth(currentBreakupPhase)'));
 assert.ok(wetland.includes('fwidth(currentCoordinate)'));
 assert.ok(wetland.includes('wetlandUv = vUv - uFlow * uTime'));
 assert.ok(!/uStorm|uWeather|uGlobalCalm/.test(wetland));
 assert.ok(!source.slice(end).includes('currentBreakupPhase'));
});
test('Resolved current retains the original animated detail and extinguished carrier stays extinguished',()=>{
 let change=0;
 for(let i=1;i<=32;i++)for(let j=1;j<=27;j++){
  const x=i/33,y=j/28;
  const near=sample(x,y,.1,.1);
  assert.ok(Math.abs(near-crest(x,y)*mask(phase(x,y)))<1e-12);
  change=Math.max(change,Math.abs(near-sample(x-.012*2,y+.009*2,.1,.1)));
  for(const width of [.1,.75,2])assert.equal(sample(x,y,width,2),0);
 }
 assert.ok(change>.1);
});
test('Coarse current mask retains its mean without introducing energy into the carrier',()=>{
 let total=0;
 for(let i=0;i<65536;i++)total+=mask(i*2*Math.PI/65536);
 const mean=total/65536;
 assert.ok(Math.abs(mean-.38313846)<1e-7);
 let tested=0;
 for(let i=1;i<=32;i++)for(let j=1;j<=27;j++){
  const x=i/33,y=j/28,c=crest(x,y);
  if(c<.1)continue;
  const near=sample(x,y,.1,.1),mid=sample(x,y,.75,.1),far=sample(x,y,2,.1);
  assert.ok(Math.abs(far-c*mean)<1e-7);
  assert.ok(mid>=Math.min(near,far)-1e-12&&mid<=Math.max(near,far)+1e-12);
  assert.ok(far<=c);
  tested++;
 }
 assert.ok(tested>30);
});
