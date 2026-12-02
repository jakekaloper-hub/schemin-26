import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const source=readFileSync(new URL('../regional-assets.mjs',import.meta.url),'utf8');
const smooth=(a,b,x)=>{const q=Math.max(0,Math.min(1,(x-a)/(b-a)));return q*q*(3-2*q);};
// Local linearized radial footprint, controlled CPU estimate rather than GPU pixels.
const response=(x,y,t,step,broad)=>{
  const d=Math.hypot(x,y);
  const footprint=f=>f*step*(Math.abs(x)+Math.abs(y))/Math.max(d,1e-8);
  const gain=f=>1-smooth(.35,1.15,footprint(f));
  const fine=(1-smooth(.32,1.05,d))*Math.max(0,Math.sin(d*12-t*2.05))**8*gain(12);
  const wide=.32*(1-smooth(.45,1.65,d))*Math.max(0,Math.sin(d*3.2-t*2.05))**2*gain(3.2);
  return broad?Math.max(fine,wide):fine;
};
test('pad optics follow the existing physical broad phase and band, independently filtered',()=>{
  assert.match(source,/float padBroadCoordinate=padDistance\*3\.2-uTime\*2\.05;/);
  assert.match(source,/float padBroadGain=1\.-smoothstep\(\.35,1\.15,fwidth\(padBroadCoordinate\)\);\s*if\(padDistance<1\.65\)/);
  assert.match(source,/padContactWake=max\(padContactWake,max\(padInterior\*padCrest,\.32\*padBroadEnvelope\*padBroadCrest\)\)/);
  let samples=0,additional=0,peak=0,motion=0;
  for(let a=0;a<24;a++)for(let i=1;i<=18;i++)for(let j=0;j<16;j++){
    const theta=a*Math.PI/12,d=i*1.65/18,x=d*Math.cos(theta),y=d*Math.sin(theta),t=j*.29;
    const old=response(x,y,t,.14,false),now=response(x,y,t,.14,true);
    assert.ok(Number.isFinite(now)&&now>=old&&now<=1);
    assert.ok(response(x,y,t,.008,true)>=response(x,y,t,.008,false));
    assert.equal(response(x,y,t,.9,true),0);
    if(now>old+.01)additional++;
    peak=Math.max(peak,now);motion=Math.max(motion,Math.abs(now-response(x,y,t+.5,.14,true)));samples++;
  }
  assert.equal(samples,6912);assert.ok(additional>1000);assert.ok(motion>.1);
  assert.equal(response(1.65,0,1,.008,true),0);
  assert.equal(response(2,0,1,.008,true),0);
  console.log('PAD_BROAD_OPTICS_CPU',JSON.stringify({samples,additional,peak,motion}));
});
