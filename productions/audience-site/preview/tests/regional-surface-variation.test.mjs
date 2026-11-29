import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {regionalSurfaceVariation} from '../regional-assets.mjs';

const n=128;
const oldNoise=(x,y)=>(Math.sin(x*31.71+y*17.19)*437.3)%1;
const newNoise=(x,y)=>regionalSurfaceVariation((x+.5)/n,(y+.5)/n);
function stats(sample){
  let sum=0,neighbor=0,blockEnergy=0;
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){
    const v=sample(x,y);
    assert.ok(Number.isFinite(v)&&Math.abs(v)<=1);
    sum+=v;
    neighbor+=Math.abs(v-sample((x+1)%n,y))+Math.abs(v-sample(x,(y+1)%n));
  }
  for(let y=0;y<n;y+=8)for(let x=0;x<n;x+=8){
    let block=0;
    for(let dy=0;dy<8;dy++)for(let dx=0;dx<8;dx++)block+=sample(x+dx,y+dy);
    blockEnergy+=(block/64)**2;
  }
  return {mean:sum/(n*n),neighbor:neighbor/(2*n*n),mipRms:Math.sqrt(blockEnergy/(n*n/64))};
}
test('bounded periodic surface variation retains coherent detail at coarser sampling',()=>{
  const before=stats(oldNoise),after=stats(newNoise);
  assert.ok(Math.abs(after.mean)<1e-10);
  assert.ok(after.mipRms>before.mipRms*1.5);
  assert.ok(after.neighbor<before.neighbor*.65);
});
test('regional surface field and slopes are continuous across both repeat edges',()=>{
  const d=1e-5,f=regionalSurfaceVariation;
  for(let i=0;i<=128;i++){
    const t=i/128;
    assert.ok(Math.abs(f(0,t)-f(1,t))<1e-10);
    assert.ok(Math.abs(f(t,0)-f(t,1))<1e-10);
    assert.ok(Math.abs((f(d,t)-f(-d,t))-(f(1+d,t)-f(1-d,t)))<1e-10);
    assert.ok(Math.abs((f(t,d)-f(t,-d))-(f(t,1+d)-f(t,1-d)))<1e-10);
  }
});
test('surface variation feeds only the existing shared material textures',()=>{
  const src=readFileSync(new URL('../regional-assets.mjs',import.meta.url),'utf8');
  const tex=src.slice(src.indexOf('  function texture(kind)'),src.indexOf('  const stoneTexture='));
  assert.ok(tex.includes('const noise=regionalSurfaceVariation((x+.5)/n,(y+.5)/n);let v=220+noise*16;'));
  assert.ok(tex.includes("v=128+92*face+noise*(10+6*face);}else if(kind==='wood')v-=regionalWoodGrain"));
  assert.ok(tex.includes('t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(2,2)'));
  assert.ok(tex.includes('t.generateMipmaps=true;t.colorSpace=THREE.SRGBColorSpace'));
  assert.ok(src.includes('map:t,bumpMap:t,bumpScale:t?.08:0'));
});
