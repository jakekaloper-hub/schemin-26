import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const source=readFileSync(new URL('../regional-assets.mjs',import.meta.url),'utf8');
const smooth=(a,b,x)=>{const q=Math.max(0,Math.min(1,(x-a)/(b-a)));return q*q*(3-2*q);};
const thread=p=>.5+.5*Math.sin(p);
const river=p=>smooth(.47,.86,.5+.5*Math.sin(p));
const mix=(a,b,w)=>a*(1-w)+b*w;
const filtered=(fn,mean,p,w)=>mix(fn(p),mean,smooth(.35,1.15,w));
test('Temple independent foam masks are filtered before carrier composition, not in the vertex shader',()=>{
  const frag=source.slice(source.indexOf('fragmentShader:`uniform float uTime;'),source.indexOf('function wetlandWaterDisk'));
  const fall=frag.slice(frag.indexOf('if(uFall>.5){'),frag.indexOf('}else if(uWetland>.5){'));
  const run=frag.slice(frag.indexOf('}else if(uRiver>.5){'),frag.indexOf('}else if(uPond>.5){'));
  for(const [body,phase,filter,compose] of [
    [fall,'float threadBreakPhase=vUv.y*25.-uTime*3.6+vUv.x*8.;','brokenThread=mix(brokenThread,.5,smoothstep(.35,1.15,fwidth(threadBreakPhase)));','threadLight=foamThread*brokenThread*sideFade*endFade'],
    [run,'float riverFoamBreakPhase=runningUv.y*29.+vUv.x*6.-uTime*.72;','riverFoamBreak=mix(riverFoamBreak,.3909107415,smoothstep(.35,1.15,fwidth(riverFoamBreakPhase)));','riverFoam=riverFoamLine*riverFoamBreak*riverInterior']
  ]){
    assert.ok(body.includes(phase));
    assert.ok(body.indexOf(phase)<body.indexOf(filter)&&body.indexOf(filter)<body.indexOf(compose));
    assert.ok(body.includes(filter)&&body.includes(compose));
  }
  assert.ok(fall.includes('*(1.-smoothstep(.35,1.15,threadFootprint))'));
  assert.ok(run.includes('*(1.-smoothstep(.35,1.15,fwidth(riverFoamCoordinate)))'));
  assert.ok(!source.slice(0,source.indexOf('fragmentShader:`uniform float uTime;')).includes('threadBreakPhase'));
  assert.ok(!source.slice(0,source.indexOf('fragmentShader:`uniform float uTime;')).includes('riverFoamBreakPhase'));
});
test('phase mean retains mask energy and fully resolved motion while coarse masks stop oscillating',()=>{
  for(const [fn,mean] of [[thread,.5],[river,.3909107415]]){
    let sum=0;const n=32768;
    for(let i=0;i<n;i++){
      const p=2*Math.PI*(i+.5)/n;
      sum+=fn(p);
      assert.ok(Math.abs(filtered(fn,mean,p,.35)-fn(p))<1e-12);
      assert.ok(Math.abs(filtered(fn,mean,p,1.15)-mean)<1e-12);
      for(const w of [.35,.5,.75,1.15]){
        const v=filtered(fn,mean,p,w);assert.ok(v>=0&&v<=1);
      }
    }
    assert.ok(Math.abs(sum/n-mean)<1e-8);
  }
});
test('anisotropic footprints can resolve the carrier independently of breakup, and filtering cannot revive a faded carrier',()=>{
  const dx=.001,dy=.05;
  const footprint=(fn,u,v)=>Math.abs(fn(u+dx,v)-fn(u,v))+Math.abs(fn(u,v+dy)-fn(u,v));
  for(const [carrier,mask,v,fn,mean] of [
    [(u,v)=>u*47+Math.sin(v*13)*1.1,(u,v)=>v*25+u*8,Math.PI/(2*13)-dy/2,thread,.5],
    [(u,v)=>u*42+Math.sin(v*13)*.7,(u,v)=>v*29+u*6,Math.PI/(2*13)-dy/2,river,.3909107415]
  ]){
    const carrierWidth=footprint(carrier,.5,v),maskWidth=footprint(mask,.5,v);
    assert.ok(carrierWidth<.35&&maskWidth>1.15);
    assert.equal(filtered(fn,mean,mask(.5,v),maskWidth),mean);
    for(const carrierWidth of [.1,.65,1.15,2]){
      const gain=1-smooth(.35,1.15,carrierWidth);
      const contribution=gain*filtered(fn,mean,mask(.5,v),maskWidth);
      assert.ok(contribution>=0&&contribution<=gain);
      if(carrierWidth>=1.15)assert.equal(contribution,0);
    }
  }
});
