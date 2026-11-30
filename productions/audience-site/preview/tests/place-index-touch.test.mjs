import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';
const source=readFileSync(new URL('../app.mjs',import.meta.url),'utf8');
const handler=source.match(/^\$\('#placesToggle'\)\.onclick=.*;$/m)?.[0];
assert.ok(handler,'Expected existing single-line place-index handler');
function fixture(coarse,detail,hidden=true){
 const focused=[],expanded=[];let escapes=0;
 const focus=id=>options=>focused.push({id,options});
 const toggle={setAttribute:(name,value)=>expanded.push([name,value])};
 const panel={hidden};
 const nodes={'#placesToggle':toggle,'#placesPanel':panel,'#placeSearch':{focus:focus('search')},'#placesClose':{focus:focus('close')}};
 new Function('$','escapePanels','matchMedia',handler)(id=>nodes[id],()=>{escapes++;panel.hidden=true;},query=>{assert.equal(query,'(pointer:coarse)');return {matches:coarse};});
 toggle.onclick({detail});
 return {focused,expanded,hidden:panel.hidden,escapes};
}
test('coarse pointer opens the list without focusing the text input',()=>{
 const result=fixture(true,1);
 assert.deepEqual(result.focused,[{id:'close',options:{preventScroll:true}}]);
 assert.equal(result.hidden,false);
 assert.deepEqual(result.expanded,[['aria-expanded','true']]);
 assert.equal(result.escapes,1);
});
test('keyboard activation on a coarse-pointer device retains search focus',()=>{
 assert.equal(fixture(true,0).focused[0].id,'search');
});
test('fine pointer activation retains search focus',()=>{
 assert.equal(fixture(false,1).focused[0].id,'search');
});
test('closing the index does not focus its hidden controls',()=>{
 const result=fixture(true,1,false);
 assert.deepEqual(result.focused,[]);
 assert.deepEqual(result.expanded,[['aria-expanded','false']]);
 assert.equal(result.hidden,true);
});
