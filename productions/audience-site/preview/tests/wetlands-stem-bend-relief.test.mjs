import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const source=readFileSync(new URL('../regional-assets.mjs',import.meta.url),'utf8');
const start=source.indexOf('  function wetlandWaterlineStems(g){');
const end=source.indexOf('  // One shared set of the pre-existing foliage-disc',start);
const stem=source.slice(start,end);
const dot=(a,b)=>a.reduce((sum,v,i)=>sum+v*b[i],0);
const norm=a=>{const l=Math.hypot(...a);return a.map(v=>v/l);};
const transformed=(n,bend,w,h)=>norm([n[0],n[1]-2*bend*w/h*(n[0]+.58*n[2]),n[2]]);
const tangent=(v,bend,w,h)=>[v[0]+2*bend*w/h*v[1],v[1],v[2]+.58*2*bend*w/h*v[1]];
const light=norm([.55,.78,.30]);
const relief=n=>.82+.18*Math.max(dot(n,light),0);

test('the existing rooted stems carry actual height and use bend-corrected normals under shared light and fog',()=>{
 assert.ok(start>=0&&end>start);
 for(const term of [
  'count=26','h=.55+(i%3)*.15','sway.push(phase,weight,h);',
  "geo.setAttribute('aSway',new THREE.Float32BufferAttribute(sway,3));",
  'attribute vec3 aSway;','float rooted=aSway.y*aSway.y;',
  'p.x+=bend*rooted;p.z+=bend*rooted*.58;',
  'float stemSlope=2.*bend*aSway.y/aSway.z;',
  'vec3 n=normal;','n.y-=stemSlope*(n.x+.58*n.z);','vStemNormal=normalize(n);',
  'float stemRelief=.82+.18*max(dot(normalize(vStemNormal),normalize(vec3(.55,.78,.30))),0.);',
  'gl_FragColor=vec4(uStem*(.90+.08*vTip)*stemRelief,1.);',
  'gl_FragColor.rgb*=.45+.55*clamp(uLightLevel,0.,1.);','#include <fog_fragment>',
  'geo.boundingSphere.radius+=.10;','drawBudgetDelta:1'
 ])assert.ok(stem.includes(term),term);
 assert.ok(!/uStorm|uWeather|uRain/.test(stem));
 assert.ok(stem.indexOf('vStemNormal=normalize(n);')<stem.indexOf('gl_Position='));
});

test('inverse-transpose normals stay perpendicular to the actual bent side tangents, including tapered stems',()=>{
 let maxError=0,maxUncorrected=0,count=0;
 for(const h of [.55,.70,.85])for(let i=0;i<26;i++)for(let k=0;k<16;k++)for(const w of [0,.25,.5,.75,1]){
  const phase=i*2.399,t=k*.47;
  const bend=.060*Math.sin(t*.65+phase)+.018*Math.sin(t*1.17+phase*1.33);
  const angle=k*Math.PI/8,radial=[Math.cos(angle),0,Math.sin(angle)];
  // Radius falls by .02 across the exact original tapered cylinder height.
  const a=[-radial[2],0,radial[0]],b=[-.02/h*radial[0],1,-.02/h*radial[2]];
  const n=norm([radial[0],.02/h,radial[2]]);
  const actual=transformed(n,bend,w,h),ta=tangent(a,bend,w,h),tb=tangent(b,bend,w,h);
  maxError=Math.max(maxError,Math.abs(dot(actual,ta)),Math.abs(dot(actual,tb)));
  maxUncorrected=Math.max(maxUncorrected,Math.abs(dot(n,tb)));
  assert.ok(Math.abs(Math.hypot(...actual)-1)<1e-12);
  if(w===0)assert.ok(actual.every((v,j)=>Math.abs(v-n[j])<1e-12));
  const cap=transformed([0,1,0],bend,w,h);
  assert.ok(Math.abs(cap[1]-1)<1e-12&&cap[0]===0&&cap[2]===0);
  count++;
 }
 assert.equal(count,6240);
 assert.ok(maxError<1e-12);
 assert.ok(maxUncorrected>.1,'test must detect the old uncorrected normals');
 console.log('STEM_BEND_NORMALS',JSON.stringify({count,maxError,maxUncorrected}));
});

test('directional stem relief remains bounded, non-flat and compatible with existing day/night attenuation',()=>{
 let min=1,max=0,maxChange=0;
 for(let i=0;i<64;i++){
  const a=i*Math.PI/32,n=norm([Math.cos(a),.02/.55,Math.sin(a)]);
  for(const w of [0,.5,1])for(const bend of [-.078,0,.078]){
   const gain=relief(transformed(n,bend,w,.55));
   min=Math.min(min,gain);max=Math.max(max,gain);
   maxChange=Math.max(maxChange,Math.abs(gain-relief(n)));
   assert.ok(gain>=.82-1e-12&&gain<=1+1e-12);
   const day=(.90+.08*w)*gain,night=day*(.45+.55*.24);
   assert.ok(day>0&&night>0&&night<day&&day<=.98+1e-12);
  }
 }
 assert.ok(max-min>.08&&maxChange>.01);
});
