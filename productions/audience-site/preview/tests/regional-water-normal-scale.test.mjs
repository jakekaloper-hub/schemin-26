import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

const source=readFileSync(new URL('../regional-assets.mjs',import.meta.url),'utf8');
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const scale=(v,s)=>v.map(x=>x*s);
const normal=(a,b,fallback=[0,1,0])=>{
  const area=Math.max(Math.hypot(...a)*Math.hypot(...b),1e-24);
  const c=scale(cross(a,b),1/area),m=Math.hypot(...c);
  return m>.00001?scale(c,1/m):fallback;
};

test('all five existing regional water normal branches condition cross area before the degeneracy check',()=>{
  assert.ok(source.includes('float waterDerivativeArea=max(length(dFdx(vWorld))*length(dFdy(vWorld)),1e-24);'));
  for(const [crossName,sizeName,fallback] of [
    ['faceCross','faceSize','0.,0.,1.'],
    ['wetlandFace','wetlandFaceSize','0.,1.,0.'],
    ['riverFace','riverFaceSize','0.,1.,0.'],
    ['pondCross','pondCrossSize','0.,1.,0.'],
    ['plungeFace','plungeFaceSize','0.,1.,0.']
  ]){
    const expected='vec3 '+crossName+'=cross(dFdx(vWorld),dFdy(vWorld));';
    const start=source.indexOf(expected);
    assert.ok(start>=0);
    const region=source.slice(start,start+400);
    assert.ok(region.indexOf(crossName+'/=waterDerivativeArea;')>0);
    assert.ok(region.indexOf(crossName+'/=waterDerivativeArea;')<region.indexOf('float '+sizeName+'=length('+crossName+')'));
    assert.ok(region.includes(sizeName+'>.00001?'+crossName+'/'+sizeName+':vec3('+fallback+')'));
  }
  assert.equal(source.split('/=waterDerivativeArea;').length-1,5);
});

test('resolved slope is independent of derivative scale and preserves geometric normal orientation',()=>{
  const a=[1,.22,0],b=[0,-.37,1],c=cross(a,b),expected=scale(c,1/Math.hypot(...c));
  for(const s of [1e-6,1e-4,.001,.01,1,10,100]){
    for(const t of [1e-6,.001,1,100]){
      const n=normal(scale(a,s),scale(b,t));
      assert.ok(n.every((x,i)=>Math.abs(x-expected[i])<1e-10));
    }
  }
  const rawCross=cross(scale(a,.001),scale(b,.001));
  assert.ok(Math.hypot(...rawCross)<.00001,'old absolute threshold would discard this valid slope');
  assert.ok(Math.abs(expected[0])>.1&&Math.abs(expected[2])>.1);
});

test('zero and nearly parallel derivatives retain finite branch-specific fallback normals',()=>{
  for(const fallback of [[0,1,0],[0,0,1]]){
    assert.deepEqual(normal([0,0,0],[1,0,0],fallback),fallback);
    assert.deepEqual(normal([1,0,0],[2,0,0],fallback),fallback);
    assert.deepEqual(normal([1,0,0],[1,1e-8,0],fallback),fallback);
  }
});
