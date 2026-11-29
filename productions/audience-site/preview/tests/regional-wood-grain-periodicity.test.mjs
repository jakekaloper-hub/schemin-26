import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {regionalWoodGrain} from '../regional-assets.mjs';

test('regional timber groove field repeats continuously on both axes',()=>{
  let min=Infinity,max=-Infinity;
  for(let i=0;i<=128;i++)for(let j=0;j<=128;j++){
    const u=i/128,v=j/128,g=regionalWoodGrain(u,v);
    min=Math.min(min,g);max=Math.max(max,g);
    assert.ok(Number.isFinite(g)&&g>=0&&g<=48);
    assert.ok(Math.abs(g-regionalWoodGrain(u+1,v))<1e-10);
    assert.ok(Math.abs(g-regionalWoodGrain(u,v+1))<1e-10);
  }
  assert.ok(min<.001&&max>47);
});

test('regional grain slopes remain continuous at the repeating tile edges',()=>{
  const d=1e-5;
  for(let i=0;i<=64;i++){
    const t=i/64;
    const dx=u=>(regionalWoodGrain(u+d,t)-regionalWoodGrain(u-d,t))/(2*d);
    const dy=v=>(regionalWoodGrain(t,v+d)-regionalWoodGrain(t,v-d))/(2*d);
    assert.ok(Math.abs(dx(0)-dx(1))<1e-6);
    assert.ok(Math.abs(dy(0)-dy(1))<1e-6);
  }
});

test('only the wood branch consumes the new grain; existing stone and sampler policy remain',()=>{
  const src=readFileSync(new URL('../regional-assets.mjs',import.meta.url),'utf8');
  const texture=src.slice(src.indexOf('  function texture(kind)'),src.indexOf('  const stoneTexture='));
  assert.match(texture,/if\(kind==='stone'\)\{const row=Math\.floor\(y\/32\),xx=\(x\+\(row%2\)\*32\)%64;if\(y%32<2\|\|xx<2\)v=128\+noise\*10;\}else if\(kind==='wood'\)v-=regionalWoodGrain\(\(x\+\.5\)\/n,\(y\+\.5\)\/n\)/);
  assert.match(texture,/t\.wrapS=t\.wrapT=THREE\.RepeatWrapping;t\.repeat\.set\(2,2\)/);
  assert.match(texture,/t\.generateMipmaps=true;t\.colorSpace=THREE\.SRGBColorSpace/);
  assert.match(src,/map:t,bumpMap:t,bumpScale:t\?\.08:0/);
});
