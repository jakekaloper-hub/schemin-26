import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

const source=readFileSync(new URL('../regional-assets.mjs',import.meta.url),'utf8');
const vertex=source.slice(source.indexOf('vertexShader:`'),source.indexOf('fragmentShader:`'));
const fragment=source.slice(source.indexOf('fragmentShader:`'));
const smooth=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t);};

test('root optical broad wave shares physical phase, envelope and existing five-site authority',()=>{
 assert.match(vertex,/rootBroadCrest=pow\(max\(sin\(rootDistance\*2\.4-uTime\*1\.6\),0\.\),2\.\)/);
 assert.match(vertex,/rootFade=1\.-smoothstep\(\.55,3\.25,rootDistance\)/);
 assert.match(fragment,/rootBroadCoordinate=rootDistance\*2\.4-uTime\*1\.6/);
 assert.match(fragment,/wakeFade=1\.-smoothstep\(\.55,3\.25,rootDistance\)/);
 assert.match(fragment,/rootBroadGain=1\.-smoothstep\(\.35,1\.15,fwidth\(rootBroadCoordinate\)\)/);
 assert.match(fragment,/rootWake=max\(rootWake,wakeFade\*max\(wakeCrest,\.32\*rootBroadCrest\)\)/);
 const start=fragment.indexOf('float wakeFade='),end=fragment.indexOf('// The channel has no stand anchors',start);
 assert.ok(start>=0&&end>start);
 const code=fragment.slice(start,end).replace(/\/\/[^\n]*/g,'').replace(/\bfloat\s+/g,'const ')
  .replace('fwidth(rootWakeCoordinate)','fineFootprint').replace('fwidth(rootBroadCoordinate)','broadFootprint');
 // Execute actual scalar fragment statements with controlled CPU footprints.
 // This is not a GLSL compiler, GPU test or pixel comparison.
 const evaluate=new Function('rootDistance','uTime','fineFootprint','broadFootprint','smoothstep','sin','pow','max',
  'let rootWake=0;'+code+'return {combined:rootWake,fine:wakeFade*wakeCrest};');
 let active=0,samples=0,peak=0,motion=0;
 for(let i=0;i<=80;i++)for(let j=0;j<96;j++){
  const d=i*.05,t=j*.125;
  const e=(ff,bf,time=t)=>evaluate(d,time,ff,bf,smooth,Math.sin,Math.pow,Math.max);
  const close=e(.1,.1),medium=e(1.2,.35),far=e(1.2,1.2);
  assert.ok(close.combined>=close.fine&&close.combined<=1);
  assert.equal(medium.fine,0);assert.equal(far.combined,0);
  assert.ok(Number.isFinite(medium.combined)&&medium.combined>=0&&medium.combined<=.32);
  if(d>=3.25)assert.equal(medium.combined,0);
  if(medium.combined>.001)active++;
  peak=Math.max(peak,medium.combined);
  motion=Math.max(motion,Math.abs(medium.combined-e(1.2,.35,t+.5).combined));
  samples++;
 }
 assert.equal(samples,7776);
 assert.ok(active>2500&&peak>.25&&motion>.15);
 console.log('ROOT_BROAD_OPTICS_CPU',JSON.stringify({samples,mediumActive:active,peak,motion}));
});
