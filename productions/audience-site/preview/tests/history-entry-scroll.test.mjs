import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

const source=readFileSync(new URL('../place-history-ui.mjs',import.meta.url),'utf8');
const entry=source.slice(source.indexOf('function enterHistory(){'),source.indexOf('function exitHistory(){'));
const exit=source.slice(source.indexOf('function exitHistory(){'),source.indexOf("$('#openHistory').onclick"));
function fixture(allowed=true){
  const trace=[],opener={isConnected:true,focus(){trace.push('opener-focus');}},
    back={focus(options){trace.push(['back-focus',options]);}},
    dialog={scroll:700,showModal(){trace.push('show');},close(){trace.push('close');},set scrollTop(n){this.scroll=n;trace.push(['scroll',n]);}},
    nodes={'#historyBack':back,'#historyPlace':{},'#historyBoundary':{}};
  const document={activeElement:opener,body:{classList:{add(){},remove(){}}}};
  const make=new Function('document','$','historyDialog','historyEntries','canControl','openPlaceHistory','closePlaceHistory','cancelWorldGesture','restoreFallbackPlace',`
    let selected={id:'place-a',name:'A'},camera={yaw:1},target={yaw:2},historySession=null,historyPreviousFocus=null,lastTime=0;
    const catalog={history:{status:'TEST'},stateAsOf:'TEST'};
    ${entry}\n${exit}
    return {enterHistory,exitHistory,select(id){selected={id,name:id};},snapshot:()=>({camera,target,historySession})};`);
  const api=make(document,k=>nodes[k],dialog,{replaceChildren(){}},()=>allowed,
    (_,id,camera)=>({locationId:id,camera:structuredClone(camera),entries:[]}),s=>s,()=>{},()=>false);
  return {api,trace,dialog};
}
test('each history session resets stale scroll after opening, before non-scrolling focus',()=>{
  const {api,trace,dialog}=fixture();api.enterHistory();
  assert.equal(dialog.scroll,0);assert.deepEqual(trace.slice(-3),['show',['scroll',0],['back-focus',{preventScroll:true}]]);
  api.exitHistory();dialog.scroll=560;api.select('place-b');api.enterHistory();
  assert.equal(dialog.scroll,0);assert.equal(api.snapshot().historySession.locationId,'place-b');
});
test('reader entry and exit preserve frozen camera and pending destination',()=>{
  const {api,trace}=fixture();api.enterHistory();assert.deepEqual(api.snapshot().target,{yaw:1});
  api.exitHistory();assert.deepEqual(api.snapshot(),{camera:{yaw:1},target:{yaw:2},historySession:null});assert.equal(trace.at(-1),'opener-focus');
});
test('blocked entry never alters scroll, focus or camera',()=>{
  const {api,trace,dialog}=fixture(false);api.enterHistory();assert.equal(dialog.scroll,700);assert.deepEqual(trace,[]);
  assert.deepEqual(api.snapshot(),{camera:{yaw:1},target:{yaw:2},historySession:null});
});
