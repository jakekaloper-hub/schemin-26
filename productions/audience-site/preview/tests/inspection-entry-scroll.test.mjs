import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

const host=readFileSync(new URL('../app.mjs',import.meta.url),'utf8');
const start=host.indexOf('function select(id){');
const end=host.indexOf('\nfunction reframeSelected(){',start);
assert.ok(start>=0&&end>start);
const entry=host.slice(start,end);
function fixture(fromIndex=true,allowed=true){
 const trace=[],nodes={},document={activeElement:null};
 const $=id=>nodes[id]??(nodes[id]={textContent:'',hidden:false,focus(options){document.activeElement=this;trace.push(['focus',id,options]);}});
 const canvas=$('#world'),index=$('#indexButton'),panel=$('#inspector');
 $('#placeList').contains=el=>el===index;
 document.activeElement=fromIndex?index:canvas;
 let scroll=600;
 Object.defineProperty(panel,'scrollTop',{get:()=>scroll,set:value=>{scroll=value;trace.push(['scroll',value,panel.hidden,$('#placeName').textContent]);}});
 const bindings=['A','B'].map(id=>({id,name:'Place '+id,zoneId:'REG-SOUTHERN-WETLANDS',landmarks:[id],canonStatus:'PERMANENT_CANON'}));
 const catalog={stateAsOf:'end_of_week_3_2026'};
 const factory=new Function('$','document','canvas','bindings','catalog','canControl','dispatch','escapePanels','reframeSelected','updateMemoryEntry','updateHistoryEntry',
  'let selected=null,inspectionReturnFocus=canvas;\n'+entry+'\nreturn {select};');
 const api=factory($,document,canvas,bindings,catalog,()=>allowed,a=>trace.push(['dispatch',a]),()=>{panel.hidden=true;},()=>trace.push('reframe'),()=>trace.push('memory'),()=>trace.push('history'));
 return {api,trace,panel,$,document,canvas};
}
test('a newly selected location resets the visible inspector after content updates and before heading focus',()=>{
 const x=fixture();x.api.select('A');
 assert.equal(x.panel.scrollTop,0);
 assert.deepEqual(x.trace.slice(-4),['memory','history',['scroll',0,false,'Place A'],['focus','#placeName',{preventScroll:true}]]);
 x.panel.scrollTop=470;x.document.activeElement=x.$('#indexButton');x.api.select('B');
 assert.equal(x.panel.scrollTop,0);
 assert.deepEqual(x.trace.slice(-2),[['scroll',0,false,'Place B'],['focus','#placeName',{preventScroll:true}]]);
});
test('canvas-origin selection resets stale panel scroll without stealing canvas focus',()=>{
 const x=fixture(false);x.api.select('B');
 assert.equal(x.panel.scrollTop,0);assert.equal(x.document.activeElement,x.canvas);
 assert.deepEqual(x.trace.at(-1),['scroll',0,false,'Place B']);
});
test('blocked selection does not alter inspector scroll or focus',()=>{
 const x=fixture(true,false);x.api.select('A');
 assert.equal(x.panel.scrollTop,600);assert.equal(x.document.activeElement,x.$('#indexButton'));
 assert.deepEqual(x.trace,[]);
});
