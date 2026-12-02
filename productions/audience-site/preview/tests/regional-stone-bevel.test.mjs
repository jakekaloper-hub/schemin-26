import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {regionalStoneFace} from '../regional-assets.mjs';

const face=(x,y)=>regionalStoneFace(x/128,y/128);
test('original staggered mortar cores and full faces survive with bounded bevel shoulders',()=>{
  let mortar=0,full=0,shoulder=0;
  for(let y=0;y<128;y++)for(let x=0;x<128;x++){
    const f=face(x+.5,y+.5),course=Math.floor(y/32),xx=(x+(course%2)*32)%64;
    assert.ok(Number.isFinite(f)&&f>=0&&f<=1);
    if(y%32<2||xx<2){assert.equal(f,0);mortar++;}
    else if(f===1)full++;
    else{assert.ok(f>0&&f<1);shoulder++;}
  }
  assert.ok(mortar>0&&full>shoulder&&shoulder>0);
  assert.equal(face(1,16),0);
  assert.equal(face(33,48),0);
  assert.equal(face(33,16),1);
  assert.equal(face(1,48),1);
  assert.equal(face(2,16),0);
  assert.equal(face(3,16),.5);
  assert.equal(face(4,16),1);
});

test('masonry relief repeats in both directions and retains smooth course boundaries',()=>{
  const d=1e-4;
  for(let i=0;i<=128;i++){
    const t=i+.37;
    for(let j=0;j<=128;j++){
      const x=j+.21,f=face(x,t);
      assert.ok(Math.abs(f-face(x+128,t))<1e-10);
      assert.ok(Math.abs(f-face(x,t+128))<1e-10);
    }
    for(const y of [0,32,64,96,128]){
      assert.equal(face(t,y),0);
      assert.ok(Math.abs(face(t,y+d)-face(t,y-d))<1e-7);
    }
    const dx=x=>(face(x+d,t)-face(x-d,t))/(2*d);
    const dy=y=>(face(t,y+d)-face(t,y-d))/(2*d);
    assert.ok(Math.abs(dx(0)-dx(128))<1e-7);
    assert.ok(Math.abs(dy(0)-dy(128))<1e-7);
  }
});

test('stone bevel feeds the existing albedo and bump texture without changing ownership or sampler',()=>{
  const src=readFileSync(new URL('../regional-assets.mjs',import.meta.url),'utf8');
  const texture=src.slice(src.indexOf('  function texture(kind)'),src.indexOf('  const stoneTexture='));
  assert.ok(texture.includes("if(kind==='stone'){const face=regionalStoneFace((x+.5)/n,(y+.5)/n);v=128+92*face+noise*(10+6*face);}else if(kind==='wood')v-=regionalWoodGrain"));
  assert.ok(texture.includes('t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(2,2)'));
  assert.ok(texture.includes('t.generateMipmaps=true;t.colorSpace=THREE.SRGBColorSpace'));
  assert.ok(src.includes('map:t,bumpMap:t,bumpScale:t?.08:0'));
});
