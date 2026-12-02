import test from 'node:test';
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {mkdtempSync,writeFileSync,rmSync,readFileSync} from 'node:fs';
import {join} from 'node:path';
import {tmpdir} from 'node:os';

const script=new URL('../tools/webgl2-journey-smoke.mjs',import.meta.url).pathname;
test('GPU capture path refuses to overwrite existing visual evidence before starting Chrome',()=>{
 const dir=mkdtempSync(join(tmpdir(),'cw-capture-guard-'));
 const guard=join(dir,'do-not-replace.txt');
 try{
  writeFileSync(guard,'ORIGINAL EVIDENCE');
  const p=spawnSync(process.execPath,[script,script,'--capture-dir',dir],{encoding:'utf8',timeout:6000});
  assert.notEqual(p.status,0);
  assert.match(p.stderr,/CAPTURE_DIRECTORY_EXISTS/);
  assert.equal(readFileSync(guard,'utf8'),'ORIGINAL EVIDENCE');
 }finally{rmSync(dir,{recursive:true,force:true});}
});
test('GPU capture rejects malformed opt-in arguments without starting Chrome',()=>{
 const p=spawnSync(process.execPath,[script,script,'--capture-dir'],{encoding:'utf8',timeout:6000});
 assert.notEqual(p.status,0);
 assert.match(p.stderr,/Optional capture argument/);
});

test('Temporal GPU evidence refuses to overwrite an existing destination before Chrome',()=>{
 const dir=mkdtempSync(join(tmpdir(),'cw-temporal-guard-'));
 const guard=join(dir,'original.txt');
 try{
  writeFileSync(guard,'PRESERVE');
  const p=spawnSync(process.execPath,[script,script,'--temporal-dir',dir],{encoding:'utf8',timeout:6000});
  assert.notEqual(p.status,0);
  assert.match(p.stderr,/TEMPORAL_DIRECTORY_EXISTS/);
  assert.equal(readFileSync(guard,'utf8'),'PRESERVE');
 }finally{rmSync(dir,{recursive:true,force:true});}
});
test('Temporal evidence and standard captures are mutually exclusive',()=>{
 const p=spawnSync(process.execPath,[script,script,'--temporal-dir','/tmp/a','--capture-dir','/tmp/b'],{encoding:'utf8',timeout:6000});
 assert.notEqual(p.status,0);
 assert.match(p.stderr,/Optional capture argument/);
});

test('History sweep refuses an existing destination and is mutually exclusive with image modes',()=>{
 const dir=mkdtempSync(join(tmpdir(),'cw-history-guard-'));
 const guard=join(dir,'original.txt');
 try{
  writeFileSync(guard,'PRESERVE');
  const p=spawnSync(process.execPath,[script,script,'--history-sweep-dir',dir],{encoding:'utf8',timeout:6000});
  assert.notEqual(p.status,0);
  assert.match(p.stderr,/HISTORY_DIRECTORY_EXISTS/);
  assert.equal(readFileSync(guard,'utf8'),'PRESERVE');
  const mixed=spawnSync(process.execPath,[script,script,'--history-sweep-dir','/tmp/a','--capture-dir','/tmp/b'],{encoding:'utf8',timeout:6000});
  assert.notEqual(mixed.status,0);
  assert.match(mixed.stderr,/Optional capture argument/);
 }finally{rmSync(dir,{recursive:true,force:true});}
});

test('DPR image evidence refuses overwrite and incompatible capture options',()=>{
 const dir=mkdtempSync(join(tmpdir(),'cw-dpr-guard-'));
 const guard=join(dir,'original.txt');
 try{
  writeFileSync(guard,'PRESERVE');
  const p=spawnSync(process.execPath,[script,script,'--dpr-evidence-dir',dir],{encoding:'utf8',timeout:6000});
  assert.notEqual(p.status,0);
  assert.match(p.stderr,/DPR_DIRECTORY_EXISTS/);
  assert.equal(readFileSync(guard,'utf8'),'PRESERVE');
  for(const args of [['--dpr-evidence-dir'],['--dpr-evidence-dir','--dpr-check'],['--dpr-evidence-dir','/tmp/a','--capture-dir','/tmp/b'],['--dpr-evidence-dir','/tmp/a','--dpr-check']]){
   const mixed=spawnSync(process.execPath,[script,script,...args],{encoding:'utf8',timeout:6000});
   assert.notEqual(mixed.status,0);
   assert.match(mixed.stderr,/Optional capture argument/);
  }
 }finally{rmSync(dir,{recursive:true,force:true});}
});

// Exercise the actual transport function without launching a browser. The fake
// socket and controlled timer test cleanup only, never a rendered-frame claim.
test('CDP requests release pending entries on reply, timeout and send failure',async()=>{
 const {runInNewContext}=await import('node:vm');
 const source=readFileSync(script,'utf8');
 const transport=source.slice(source.indexOf('function cdp('),source.indexOf('async function evaluate('));
 const pending=new Map(),timers=new Map(),sent=[];
 let timerId=0;
 const ws={send:message=>sent.push(JSON.parse(message))};
 const cdp=runInNewContext(transport+'\ncdp',{nextId:0,pending,ws,
  setTimeout:(fn,ms)=>{assert.equal(ms,30000);timers.set(++timerId,fn);return timerId;},
  clearTimeout:id=>timers.delete(id)});
 const reply=cdp('Runtime.evaluate',{expression:'1'});
 assert.deepEqual(sent[0],{id:1,method:'Runtime.evaluate',params:{expression:'1'}});
 const request=pending.get(1);pending.delete(1);request.ok({result:1});
 assert.deepEqual(await reply,{result:1});assert.equal(timers.size,0);
 const timeout=cdp('Page.navigate');const callback=timers.get(2);timers.delete(2);callback();
 await assert.rejects(timeout,/CDP_RESPONSE_TIMEOUT: Page.navigate/);assert.equal(pending.size,0);
 ws.send=()=>{throw Error('socket closed');};
 await assert.rejects(cdp('Page.captureScreenshot'),/socket closed/);
 assert.equal(timers.size,0);assert.equal(pending.size,0);
});

// The host can honor the OS reduced-motion preference and render just one frame.
// Resume must be a real control interaction before demanding a second frame.
test('GPU smoke waits for exploration, resumes paused motion, then requires another frame',async()=>{
 const {runInNewContext}=await import('node:vm');
 const source=readFileSync(script,'utf8');
 const start=source.indexOf('async function waitForExplorationMotion(){');
 assert.ok(start>=0,'Missing exploration/motion gate');
 const gate=source.slice(start,source.indexOf('async function main(){',start));
 for(const initiallyPaused of [true,false]){
  let paused=initiallyPaused,phase='REVEALING',frames=1;
  const events=[];
  const waitForExplorationMotion=runInNewContext(gate+'\nwaitForExplorationMotion',{
   snapshot:async()=>({state:{phase},stats:{frames}}),
   until:async(check,label)=>{
    events.push(label);
    if(label==='exploration readiness'){
     assert.equal(await check(),false);phase='EXPLORING';
    }else{assert.equal(paused,false,'Cannot demand a moving frame while paused');frames=2;}
    assert.ok(await check());
   },
   evaluate:async()=>{assert.equal(phase,'EXPLORING');return String(paused);},
   click:async selector=>{assert.equal(selector,'#motionToggle');assert.equal(paused,true);paused=false;events.push('resume');}
  });
  await waitForExplorationMotion();
  assert.deepEqual(events,initiallyPaused?['exploration readiness','resume','exploration moving frame']:['exploration readiness','exploration moving frame']);
 }
 assert.ok(source.includes('await waitForExplorationMotion();'),'Main must use the tested gate');
});
