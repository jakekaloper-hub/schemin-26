import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const source=readFileSync(new URL('../regional-assets.mjs',import.meta.url),'utf8');
const smooth=(lo,hi,x)=>{const q=Math.max(0,Math.min(1,(x-lo)/(hi-lo)));return q*q*(3-2*q);};
const grain=(a,b,sumWidth,diffWidth)=>.5+.5*Math.sin(a)*Math.sin(b)+.25*(Math.cos(a+b)*smooth(.35,1.15,sumWidth)-Math.cos(a-b)*smooth(.35,1.15,diffWidth));
const micro=(phase,width)=>{const x=.5+.5*Math.sin(phase);return x+(.5-x)*smooth(.35,1.15,width);};
test("pond fragment filters only tonal signals before composition",()=>(function(source,assert){
const frag=source.slice(source.indexOf('fragmentShader:`uniform float uTime;'),source.indexOf('function wetlandWaterDisk'));
const pond=frag.slice(frag.indexOf('}else if(uPond>.5){'),frag.indexOf('}else if(uPlunge>.5){'));
const seq=['float micro=.5+.5*sin(p.x*7.3+sin(p.y*8.2+uTime*.17));','float pondMicroPhase=p.x*7.3+sin(p.y*8.2+uTime*.17);','micro=mix(micro,.5,smoothstep(.35,1.15,fwidth(pondMicroPhase)));','float shoreGrain=.5+.5*sin(p.x*17.3+uTime*.14)','float shorePhaseX=p.x*17.3+uTime*.14;','float shorePhaseY=p.y*15.1-uTime*.11;','float shoreSum=shorePhaseX+shorePhaseY;','float shoreDifference=shorePhaseX-shorePhaseY;','float shoreSumBlend=smoothstep(.35,1.15,fwidth(shoreSum));','float shoreDifferenceBlend=smoothstep(.35,1.15,fwidth(shoreDifference));','shoreGrain+=.25*(cos(shoreSum)*shoreSumBlend-cos(shoreDifference)*shoreDifferenceBlend);','float shoreMix=clamp(shoreBand*(.91+.09*shoreGrain),0.,1.);','pondTint*=.98+.04*micro;'];
let previous=-1;for(const statement of seq){const i=pond.indexOf(statement);assert.ok(i>previous,statement);previous=i;}
assert.ok(!source.slice(0,source.indexOf('fragmentShader:`uniform float uTime;')).includes('shoreSumBlend'));
assert.ok(pond.includes('float shoreBand=smoothstep(.43,.96,shoreRadius);'));
})(source,assert));
test("resolved detail is unchanged, unresolved detail retains its mean and intermediate weights are bounded",()=>(function(source,assert){
let sum=0;const n=128;
for(let i=0;i<n;i++)for(let j=0;j<n;j++){
const a=2*Math.PI*(i+.5)/n,b=2*Math.PI*(j+.5)/n;
const original=.5+.5*Math.sin(a)*Math.sin(b);
assert.ok(Math.abs(grain(a,b,.35,.35)-original)<1e-12);
assert.ok(Math.abs(grain(a,b,1.15,1.15)-.5)<1e-12);
assert.ok(Math.abs(micro(a,.35)-(.5+.5*Math.sin(a)))<1e-12);
assert.ok(Math.abs(micro(a,1.15)-.5)<1e-12);
for(const w of [.35,.6,.9,1.15])for(const v of [.35,.6,.9,1.15]){
const g=grain(a,b,w,v);assert.ok(g>=-1e-12&&g<=1+1e-12);
assert.ok(micro(a,w)>=0&&micro(a,w)<=1);
}
sum+=grain(a,b,.6,.9);
}
assert.ok(Math.abs(sum/(n*n)-.5)<1e-12);
})(source,assert));
test("oblique footprints preserve either resolved diagonal and coarse shore gradient",()=>(function(source,assert){
for(const a of [0,.2,1,2,3,5])for(const b of [0,.4,1.5,3,6]){
assert.ok(Math.abs(grain(a,b,2,.1)-(.5+.25*Math.cos(a-b)))<1e-12);
assert.ok(Math.abs(grain(a,b,.1,2)-(.5-.25*Math.cos(a+b)))<1e-12);
}
const gradient=(r,g)=>smooth(.43,.96,r)*(.91+.09*g);
assert.ok(gradient(.93, .5)>gradient(.5,.5));
assert.ok(gradient(0,.5)===0);
assert.ok(Math.abs((.98+.04*micro(2,2))-1)<1e-12);
const dx=[.07,.07*17.3/15.1],dy=[.001,-.001*17.3/15.1];
const aX=17.3*dx[0],bX=15.1*dx[1],aY=17.3*dy[0],bY=15.1*dy[1];
const sumWidth=Math.abs(aX+bX)+Math.abs(aY+bY),diffWidth=Math.abs(aX-bX)+Math.abs(aY-bY);
assert.ok(sumWidth>1.15&&diffWidth<.35);
assert.ok(Math.abs(grain(1,2,sumWidth,diffWidth)-(.5+.25*Math.cos(-1)))<1e-12);
})(source,assert));
