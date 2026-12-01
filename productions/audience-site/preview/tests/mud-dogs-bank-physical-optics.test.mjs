import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const source=readFileSync(new URL('../regional-assets.mjs',import.meta.url),'utf8');
const smooth=(a,b,x)=>{const q=Math.max(0,Math.min(1,(x-a)/(b-a)));return q*q*(3-2*q);};
const gain=x=>1-smooth(.35,1.15,x);
test('swamp bank optical lap follows its existing physical crest with seam-safe local gradients',()=>{
 const start=source.indexOf('// Mud Dogs\' broad optical lap'),end=source.indexOf('// Illustrative surface reflectance',start);
 assert.ok(start>=0&&end>start);
 const f=source.slice(start,end);
 assert.ok(source.includes('lapPhase-(lapRadius-.90)*37.'));
 assert.ok(f.includes('if(uRootSiteCount>.5)'));
 assert.ok(f.includes('bankRadius*55.-uTime*2.15-1.7'));
 assert.ok(f.includes('-(bankRadius-.90)*37.'));
 assert.ok(f.includes('36.*bankDelta/max(length(bankDelta),.00001)'));
 assert.ok(f.includes('(.43*7./13.)*cos(bankAngle*7.+uTime*.27)*bankBreakGradient'));
 assert.ok(f.includes('abs(dot(swampLapGradient,dFdx(vUv)))'));
 assert.ok(f.includes('abs(dot(swampLapGradient,dFdy(vUv)))'));
 assert.ok(f.includes('bankBreakFootprint*11./13.'));
 assert.ok(f.includes('contactLight=max(contactLight,vec3(.09,.12,.073)*swampLapOptical*uBankContact)'));
 assert.ok(f.includes('smoothstep(.76,.84,bankRadius)'));
 assert.ok(f.includes('1.-smoothstep(.94,.99,bankRadius)'));
 assert.ok(!/uStorm|uWeather|fwidth\(bankAngle/.test(f));
});
test('bank lap retains medium-distance motion and preserves the rim and contact ceiling',()=>{
 // Local analytic UV derivatives, not measured GPU pixels.
 const sample=(x,y,t,h)=>{
  const r=2*Math.hypot(x,y),a=Math.atan2(y,x),den=Math.max(x*x+y*y,.00001);
  const ax=-y/den,ay=x/den;
  const phase=r*55-t*2.15-1.7+.43*Math.sin(a*7+t*.27)-(r-.90)*37;
  const radial=Math.max(Math.hypot(x,y),.00001),ang=.43*7*Math.cos(a*7+t*.27);
  const fp=h*(Math.abs(36*x/radial+ang*ax)+Math.abs(36*y/radial+ang*ay));
  const br=.55+.45*Math.sin(a*11-t*.43),fade=1-gain(h*11*(Math.abs(ax)+Math.abs(ay)));
  const broad=.32*Math.max(Math.sin(phase),0)**2*gain(fp)*(br+(.55-br)*fade)
    *smooth(.76,.84,r)*(1-smooth(.94,.99,r));
  const d=r-(.90+.009*Math.sin(a*9+t*.31)+.006*Math.sin(a*17-t*.20));
  const dw=.081*Math.cos(a*9+t*.31)+.102*Math.cos(a*17-t*.20);
  const oldGain=gain(h*(Math.abs(2*x/radial-dw*ax)+Math.abs(2*y/radial-dw*ay))/.022);
  const oldBreak=.45+.55*(.5+.5*Math.sin(a*13+t*.63));
  const oldMask=oldBreak+(.725-oldBreak)*(1-gain(h*13*(Math.abs(ax)+Math.abs(ay))));
  const fine=(1-smooth(0,.022,Math.abs(d)))*oldGain*oldMask*smooth(.73,.84,r)*(1-smooth(.955,.995,r));
  return {fine,broad,combined:Math.max(fine,broad)};
 };
 let samples=0,extra=0,peak=0,motion=0;
 for(let i=0;i<96;i++)for(const r of [.74,.76,.80,.84,.88,.90,.92,.94,.97,.99,1])for(const t of [0,.7,2,4,8,12]){
  const a=i*Math.PI/48,x=r*.5*Math.cos(a),y=r*.5*Math.sin(a);
  const near=sample(x,y,t,.002),mid=sample(x,y,t,.019),far=sample(x,y,t,.08);
  assert.ok(near.combined>=near.fine&&near.combined<=1);
  assert.ok(mid.broad>=0&&mid.broad<=.32);
  assert.ok(far.broad<1e-12);
  if(r<=.76||r>=.99)assert.ok(mid.broad<1e-12);
  if(mid.combined>mid.fine+.001)extra++;
  peak=Math.max(peak,mid.broad);
  motion=Math.max(motion,Math.abs(mid.broad-sample(x,y,t+.5,.019).broad));samples++;
 }
 for(const t of [0,2,7])assert.ok(Math.abs(sample(-.45,1e-8,t,.019).broad-sample(-.45,-1e-8,t,.019).broad)<1e-5);
 assert.equal(samples,6336);assert.ok(extra>500&&peak>.05&&motion>.05);
 console.log('SWAMP_LAP_OPTICS_CPU',JSON.stringify({samples,extra,peak,motion}));
});
