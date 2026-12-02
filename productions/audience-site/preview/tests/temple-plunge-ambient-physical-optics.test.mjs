import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const source=readFileSync(new URL('../regional-assets.mjs',import.meta.url),'utf8');
const smooth=(a,b,x)=>{const q=Math.max(0,Math.min(1,(x-a)/(b-a)));return q*q*(3-2*q);};
const gain=x=>1-smooth(.35,1.15,x);
test('ambient pool optical crest follows existing physical radial phase and preserves its envelope',()=>{
 const b=source.indexOf('}else if(uPlunge>.5){'),e=source.indexOf('}else{',b);
 assert.ok(b>=0&&e>b);
 const f=source.slice(b,e),v=source.slice(source.indexOf('if(uPlunge>.5){'),source.indexOf('if(uPond>.5){'));
 assert.ok(v.includes('plungeWave=sin(plungeRadius*29.-uTime*1.75+sin(uv.x*13.)*.23)'));
 assert.ok(v.includes('plungeHold=1.-smoothstep(.64,.96,plungeRadius)'));
 assert.ok(f.includes('poolPhysicalRadius=length(p)'));
 assert.ok(f.includes('poolPhysicalCoordinate=poolPhysicalRadius*29.-uTime*1.75+sin(vUv.x*13.)*.23'));
 assert.ok(f.includes('fwidth(poolPhysicalCoordinate)'));
 assert.ok(f.includes('poolPhysicalHold=1.-smoothstep(.64,.96,poolPhysicalRadius)'));
 assert.ok(f.includes('ring=max(ring,.36*poolPhysicalCrest*poolPhysicalHold)'));
 assert.ok(f.includes('ring*.55+foam*.45'));
 assert.ok(f.includes('boundary=1.-smoothstep(.63,.94,length(p))'));
 assert.ok(f.includes('impactCrest=max(impactCrest,.38*impactBroadOptical)'));
 assert.ok(!/uStorm|uWeather|uGlobalCalm/.test(f));
 assert.ok(!/poolPhysicalCoordinate/.test(source.slice(0,b)+source.slice(e)));
});
test('actual pool crest expressions retain bounded medium-footprint ordinary-time response',()=>{
 const b=source.indexOf('float poolPhysicalRadius=length(p);'),e=source.indexOf('float plungeCore=',b);
 assert.ok(b>=0&&e>b);
 // Execute the actual scalar shader expressions with analytic local footprints.
 // This is a controlled CPU approximation, not GPU derivatives or pixels.
 const code=source.slice(b,e).replace(/\bfloat /g,'let ').replace('length(p)','Math.hypot(p.x,p.y)').replace('fwidth(poolPhysicalCoordinate)','physicalFoot');
 const evalCrest=new Function('p','vUv','uTime','ring','physicalFoot','sin','pow','max','smoothstep',code+'return ring;');
 const sample=(r,a,t,h)=>{
  const x=r*Math.cos(a),y=r*Math.sin(a),u=.5+x/2,v=.5+y/2;
  const er=Math.hypot(x,1.16*y);
  const finePhase=er*31-t*2.1+.7*Math.sin(u*14+t*.35);
  const fineFoot=h*(Math.abs(62*x/er+9.8*Math.cos(u*14+t*.35))+Math.abs(62*1.16**2*y/er));
  const fine=Math.max(Math.sin(finePhase),0)**10*gain(fineFoot);
  const physicalFoot=h*(Math.abs(58*x/r+2.99*Math.cos(u*13))+Math.abs(58*y/r));
  const next=evalCrest({x,y},{x:u,y:v},t,fine,physicalFoot,Math.sin,Math.pow,Math.max,smooth);
  const broad=.36*Math.max(Math.sin(r*29-t*1.75+.23*Math.sin(u*13)),0)**2*gain(physicalFoot)*(1-smooth(.64,.96,r));
  assert.ok(Math.abs(next-Math.max(fine,broad))<1e-12);
  assert.ok(Number.isFinite(next)&&next>=fine-1e-12&&next<=1+1e-12);
  const boundary=1-smooth(.63,.94,r);
  return {next:next*boundary,fine:fine*boundary};
 };
 let samples=0,added=0,peak=0,motion=0;
 for(let i=0;i<48;i++)for(const r of [.18,.29,.40,.51,.62,.73,.84,.94,1])for(let k=0;k<24;k++){
  const a=i*Math.PI/24,t=k*.27;
  for(const h of [.001,.013,.08]){
   const s=sample(r,a,t,h);
   if(r>=.94||h===.08)assert.ok(s.next<1e-12);
  }
  const m=sample(r,a,t,.013),later=sample(r,a,t+.43,.013);
  if(m.next>m.fine+.001)added++;
  peak=Math.max(peak,m.next);motion=Math.max(motion,Math.abs(m.next-later.next));samples++;
 }
 assert.ok(added>samples*.10);
 assert.ok(peak>.07&&motion>.05);
 console.log('TEMPLE_AMBIENT_OPTICS_CPU',JSON.stringify({samples,added,peak,motion}));
});
