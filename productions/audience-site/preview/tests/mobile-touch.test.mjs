import test from 'node:test';
import assert from 'node:assert/strict';
import {tapVisibleControl} from '../tools/mobile-touch.mjs';

function fixture({hidden=false,disabled=false,occluded=false,missing=false,rect={left:10,right:110,top:800,bottom:880}}={}){
 const calls=[],child={};
 const node={hidden,disabled,scrollIntoView:options=>calls.push(['scroll',options]),getBoundingClientRect:()=>rect,contains:hit=>hit===child};
 const document={querySelector:selector=>{assert.equal(selector,'#button');return missing?null:node;},elementFromPoint:(x,y)=>{calls.push(['hit',x,y]);return occluded?{}:child;}};
 const evaluate=expression=>new Function('document','innerWidth','innerHeight','return '+expression)(document,390,844);
 const cdp=async(method,params)=>calls.push([method,params]);
 return {calls,run:()=>tapVisibleControl(cdp,evaluate,'#button')};
}
test('touches the visible clipped portion after scrolling, not an offscreen DOM click',async()=>{
 const f=fixture();await f.run();
 assert.deepEqual(f.calls,[['scroll',{block:'nearest',inline:'nearest',behavior:'instant'}],['hit',60,822],['Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:60,y:822}]}],['Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]}]]);
});
for(const [name,options,error] of [
 ['occluded',{occluded:true},/OCCLUDED_TOUCH_CONTROL/],
 ['offscreen',{rect:{left:0,right:10,top:850,bottom:900}},/OFFSCREEN_TOUCH_CONTROL/],
 ['hidden',{hidden:true},/MISSING_TOUCH_CONTROL/],
 ['disabled',{disabled:true},/MISSING_TOUCH_CONTROL/],
 ['missing',{missing:true},/MISSING_TOUCH_CONTROL/]
])test(name+' control sends no touch input',async()=>{
 const f=fixture(options);await assert.rejects(f.run(),error);assert.equal(f.calls.some(c=>c[0]==='Input.dispatchTouchEvent'),false);
});
test('invalid evaluated point fails before sending input',async()=>{
 await assert.rejects(tapVisibleControl(()=>assert.fail('unexpected input'),async()=>({x:NaN,y:1}),'#button'),/INVALID_TOUCH_POINT/);
});
