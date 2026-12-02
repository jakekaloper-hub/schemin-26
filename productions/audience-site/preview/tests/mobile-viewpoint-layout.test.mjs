import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';
const source=readFileSync(new URL('../index.template.html',import.meta.url),'utf8');
const mobile=source.split('@media(max-width:700px)')[1].split('@media(')[0];
const nav=source.match(/<nav class="controls"[^>]*>(.*?)<\/nav>/s)?.[1]??'';
const controls=mobile.match(/\.controls\{([^}]+)\}/)?.[1]??'';
const pills=mobile.match(/\.pill\{([^}]+)\}/)?.[1]??'';
test('all five source viewpoint controls remain in the mobile toolbar',()=>{
 assert.equal((nav.match(/<button\b/g)||[]).length,5);
 for(const id of ['AERIAL','OVERHEAD','PANORAMIC','wetlandsView','returnWorld'])assert.ok(nav.includes(id));
});
test('mobile toolbar allocates five equal tracks rather than overflowing intrinsic labels',()=>{
 assert.match(controls,/(?:^|;)display:grid(?:;|$)/);
 assert.match(controls,/grid-template-columns:repeat\(5,minmax\(44px,1fr\)\)/);
 assert.match(controls,/width:min\(460px,calc\(100% - 24px\)\)/);
 assert.match(controls,/white-space:normal/);
 assert.match(pills,/padding:0 4px/);
 assert.match(pills,/overflow-wrap:anywhere/);
});
test('declared single-row grid budget retains 44px touch targets and existing panel clearance',()=>{
 assert.match(controls,/bottom:82px/);
 assert.match(controls,/padding:3px/);
 assert.match(source,/\.controls\{[^}]*gap:4px[^}]*border:1px solid/);
 assert.match(source,/\.round,\.pill\{[^}]*height:44px;min-width:44px/);
 assert.match(pills,/min-width:44px/);
 for(const width of [280,320,360,390,430,700]){
  const toolbar=Math.min(460,width-24),track=(toolbar-2-6-4*4)/5;
  assert.ok(track>=44,`insufficient track at ${width}`);
  assert.ok(toolbar<=width-24);
 }
 assert.ok(82+2+6+44<141,'toolbar overlaps mobile panel baseline');
});
