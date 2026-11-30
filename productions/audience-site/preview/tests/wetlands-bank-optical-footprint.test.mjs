import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.module.js';
import {buildRegionalAssets} from '../regional-assets.mjs';

test('wetland bank contact filters only the signed optical crest footprint',()=>{
 const bindings=[{id:'LOC-MUD-DOGS-SWAMP',anchor:[42,0,16],canonStatus:'PERMANENT_CANON'}];
 const before=JSON.stringify(bindings),a=buildRegionalAssets(THREE,bindings,()=>2);
 try{
  const wet=a.water.filter(w=>['swamp','channel'].includes(w.kind));
  assert.deepEqual(wet.map(w=>w.kind),['swamp','channel']);
  for(const w of wet){
   const s=w.material.fragmentShader;
   assert.match(s,/float bankDistance=bankRadius-\(\.90\+bankWobble\);/);
   assert.match(s,/float bankOpticalGain=1\.-smoothstep\(\.35,1\.15,fwidth\(bankDistance\/\.022\)\);/);
   assert.match(s,/bankCrest=1\.-smoothstep\(\.0,\.022,abs\(bankRadius-\(\.90\+bankWobble\)\)\);/);
   assert.match(s,/contactLight=vec3\(\.09,\.12,\.073\)\*bankCrest\*bankOpticalGain\*bankBreakup\*bankMask\*uBankContact/);
   assert.doesNotMatch(w.material.vertexShader,/bankOpticalGain|bankDistance/);
   assert.equal(w.mesh.geometry.getAttribute('position').count,385);
  }
  assert.equal(a.worldMutationAllowed,false);
  assert.equal(JSON.stringify(bindings),before);
 }finally{a.dispose();}
});
const smooth=(a,b,v)=>{const t=Math.max(0,Math.min(1,(v-a)/(b-a)));return t*t*(3-2*t);};
test('signed distance footprint preserves resolved crest motion and rejects coarse aliasing',()=>{
 const distance=(x,y,t)=>{
  const angle=Math.atan2(y,x);
  return Math.hypot(x,y)-(.90+Math.sin(angle*9+t*.31)*.009+Math.sin(angle*17-t*.20)*.006);
 };
 const gain=(x,y,t,h)=>1-smooth(.35,1.15,(Math.abs(distance(x+h,y,t)-distance(x,y,t))+Math.abs(distance(x,y+h,t)-distance(x,y,t)))/.022);
 let n=0,coarse=0,motion=0;
 for(let i=0;i<72;i++)for(const r of [.885,.90,.915])for(const t of [0,2,6]){
  const angle=i*Math.PI/36,x=r*Math.cos(angle),y=r*Math.sin(angle);
  const resolved=gain(x,y,t,.002),unresolved=gain(x,y,t,.06);
  assert.equal(resolved,1);
  assert.ok(unresolved>=0&&unresolved<=1);
  n++;if(unresolved<.1)coarse++;
  const crest=tt=>(1-smooth(0,.022,Math.abs(distance(x,y,tt))))*gain(x,y,tt,.002);
  motion=Math.max(motion,Math.abs(crest(t)-crest(t+1)));
 }
 assert.ok(coarse/n>.95);assert.ok(motion>.1);
 console.log('bank distance samples',n,'coarse suppressed',coarse,'resolved temporal change',motion);
});

test('channel-only broad bank optics follow the physical ridge with bounded independent filtering',()=>{
 const bindings=[{id:'LOC-MUD-DOGS-SWAMP',anchor:[42,0,16],canonStatus:'PERMANENT_CANON'}];
 const a=buildRegionalAssets(THREE,bindings,()=>2);
 try{
  const channel=a.water.find(w=>w.kind==='channel'),swamp=a.water.find(w=>w.kind==='swamp');
  assert.equal(channel.material.uniforms.uChannel.value,1);
  assert.equal(swamp.material.uniforms.uChannel.value,0);
  const f=channel.material.fragmentShader,v=channel.material.vertexShader;
  assert.match(v,/channelBankRidge=1\.-smoothstep\(0\.,\.075,abs\(channelBankDistance\)\)/);
  assert.match(v,/channelBankHold=smoothstep\(\.76,\.84,channelDistance\)\s*\*\(1\.-smoothstep\(\.94,\.99,channelDistance\)\)/);
  assert.match(f,/if\(uChannel>\.5\)\{\s*float channelBankBroadGain=/);
  assert.match(f,/channelBankBroadGain=1\.-smoothstep\(\.35,1\.15,fwidth\(bankDistance\/\.075\)\)/);
  assert.match(f,/contactLight=max\(contactLight,vec3\(\.09,\.12,\.073\)\*channelBankBroadOptical\*bankBreakup\*uBankContact\)/);
  assert.doesNotMatch(v,/channelBankBroadGain|channelBankBroadOptical/);
  verifyBroadBank(f);
  assert.equal(a.worldMutationAllowed,false);
 }finally{a.dispose();}
});

function verifyBroadBank(fragment){
 const start=fragment.indexOf('float channelBankBroadGain=');
 const end=fragment.indexOf('contactLight=max(contactLight,',start);
 assert.ok(start>=0&&end>start);
 const scalar=fragment.slice(start,end).replace(/\bfloat\s+/g,'const ');
 const broad=new Function('bankDistance','bankRadius','smoothstep','abs','fwidth',
   scalar+'return channelBankBroadOptical;');
 const distance=(x,y,t)=>{
  const angle=Math.atan2(y,x);
  return Math.hypot(x,y)-(.90+Math.sin(angle*9+t*.31)*.009+Math.sin(angle*17-t*.20)*.006);
 };
 let samples=0,mediumActive=0,peak=0,motion=0;
 for(let i=0;i<96;i++)for(const radius of [.74,.76,.80,.84,.88,.90,.92,.94,.97,.99,1])for(const time of [0,.7,2,4,8,12]){
  const angle=i*Math.PI/48,x=radius*Math.cos(angle),y=radius*Math.sin(angle);
  const at=(h,t)=>{
   const d=distance(x,y,t);
   const footprint=Math.abs(distance(x+h,y,t)-d)+Math.abs(distance(x,y+h,t)-d);
   const fine=(1-smooth(0,.022,Math.abs(d)))*(1-smooth(.35,1.15,footprint/.022))
     *smooth(.73,.84,radius)*(1-smooth(.955,.995,radius));
   const wide=broad(d,radius,smooth,Math.abs,()=>footprint/.075);
   return {fine,wide,combined:Math.max(fine,wide)};
  };
  const near=at(.002,time),medium=at(.04,time),far=at(.20,time);
  assert.ok(near.combined>=near.fine&&near.combined<=1);
  assert.ok(medium.wide>=0&&medium.wide<=.32);
  if(radius<=.76||radius>=.99)assert.equal(medium.wide,0);
  if(medium.wide>medium.fine+.001)mediumActive++;
  assert.equal(far.wide,0);
  peak=Math.max(peak,medium.wide);
  motion=Math.max(motion,Math.abs(medium.wide-at(.04,time+.5).wide));
  samples++;
 }
 assert.equal(samples,6336);
 // This measures the small signed-distance wobble alone, before existing breakup modulation.
 assert.ok(mediumActive>1000&&peak>.15&&motion>.008);
 console.log('CHANNEL_BROAD_BANK_CPU',JSON.stringify({samples,mediumActive,peak,motion}));
}
