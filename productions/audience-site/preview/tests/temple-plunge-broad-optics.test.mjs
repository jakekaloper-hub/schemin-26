import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

function verify(source){
 const start=source.indexOf('}else if(uPlunge>.5){');
 const end=source.indexOf('}else{',start);
 assert.ok(start>=0&&end>start);
 const scoped=source.slice(start,end);
 const v=source.slice(source.indexOf('if(uPlunge>.5){'),source.indexOf('if(uPond>.5){'));
 assert.ok(v.includes('impactBroadCrest=pow(max(sin(impactDistance*13.-uTime*2.8'));
 assert.ok(scoped.includes('impactBroadCoordinate=impactRadius*13.-uTime*2.8+sin(vUv.x*19.+uTime*.3)*.28'));
 assert.ok(scoped.includes('impactCrest=max(impactCrest,.38*impactBroadOptical)'));
 assert.ok(scoped.includes('impactFoam=impactCrest*impactBreakup*impactField'));
 assert.ok(scoped.includes('vec3(.10,.15,.13)*impactFoam*boundary'));
 assert.ok(scoped.includes('gl_FragColor=vec4(plungeTint,.88)'));
 assert.ok(!/uStorm|uWeather|uGlobalCalm/.test(scoped));
 assert.ok(!source.slice(0,start).includes('impactBroadOptical')&&!source.slice(end).includes('impactBroadOptical'));
 const begin=scoped.indexOf('float impactCoordinate='),finish=scoped.indexOf('float impactBreakupPhase=',begin);
 const code=scoped.slice(begin,finish).replace(/\bfloat /g,'let ')
   .replace('fwidth(impactCoordinate)','fineFoot')
   .replace('fwidth(impactBroadCoordinate)','broadFoot');
 const smoothstep=(a,b,x)=>{const q=Math.max(0,Math.min(1,(x-a)/(b-a)));return q*q*(3-2*q);};
 const evaluate=new Function('impactRadius','uTime','vUv','fineFoot','broadFoot','sin','pow','max','smoothstep',code+'return impactCrest;');
 const raw=(r,u,t,f)=>r*f-t*2.8+Math.sin(u*19+t*.3)*.28;
 const filter=w=>1-smoothstep(.35,1.15,w);
 let samples=0,added=0,peak=0,motion=0;
 // Linearized local phase footprints on a resolved annulus; not GPU derivatives.
 for(let i=0;i<48;i++)for(const r of [.14,.20,.26,.32,.38,.44])for(let k=0;k<24;k++){
  const angle=i*Math.PI/24,t=k*.27,x=r*Math.cos(angle),y=r*Math.sin(angle);
  const u=.5+x/2,v=.554+y/2.2;
  const footprint=(f,time,step)=>step*(Math.abs(f*2*x/r+.28*19*Math.cos(u*19+time*.3))+Math.abs(f*2.2*y/r));
  const evalAt=(time,step)=>evaluate(r,time,{x:u,y:v},footprint(34,time,step),footprint(13,time,step),Math.sin,Math.pow,Math.max,smoothstep);
  const fineAt=(time,step)=>Math.max(Math.sin(raw(r,u,time,34)),0)**9*filter(footprint(34,time,step));
  const field=(1-smoothstep(.13,.52,r))*(1-smoothstep(.63,.94,Math.hypot((u-.5)*2,(v-.5)*2)));
  for(const step of [.001,.019,.09]){
   const next=evalAt(t,step),fine=fineAt(t,step);
   assert.ok(Number.isFinite(next)&&next>=fine-1e-12&&next<=1+1e-12);
   if(step===.09)assert.ok(next<1e-12);
  }
  const medium=evalAt(t,.019)*field,prior=fineAt(t,.019)*field;
  if(medium>prior+.001)added++;
  peak=Math.max(peak,medium);
  motion=Math.max(motion,Math.abs(medium-evalAt(t+.43,.019)*field));
  samples++;
 }
 assert.ok(added>samples*.20);
 assert.ok(peak>.08&&motion>.06);
 assert.ok((1-smoothstep(.13,.52,.52))===0);
 return {samples,added,peak,motion};
}

test('Temple broad optical impact follows physical phase with independently filtered fine and broad crests',()=>{
 const source=readFileSync(new URL('../regional-assets.mjs',import.meta.url),'utf8');
 console.log(JSON.stringify(verify(source)));
});
