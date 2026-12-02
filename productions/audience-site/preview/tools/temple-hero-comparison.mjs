#!/usr/bin/env node
/** Physical-GPU comparison of the same renderer at two exact held poses.
 * The temporary evidence fixture adds only a frame-control hook; never deploy it.
 * No screenshot is synthesized or drawn by the harness.
 */
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {spawn} from 'node:child_process';
import {existsSync,mkdirSync,mkdtempSync,readFileSync,rmSync,writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const [input,destination]=process.argv.slice(2);
assert.ok(input&&destination&&existsSync(input)&&!existsSync(destination),'Supply source-only observer HTML and NEW evidence directory');
const chrome=process.env.CHROME_BIN||(process.platform==='darwin'?'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome':'/usr/bin/google-chrome');
assert.ok(existsSync(chrome),'Chrome unavailable');
const hash=b=>createHash('sha256').update(b).digest('hex');
const scratch=mkdtempSync(join(tmpdir(),'temple-hero-comparison-'));
const source=readFileSync(input,'utf8');
const needle='// Graphics loss is terminal for this preview instance; retry is an explicit reload.';
assert.equal(source.split(needle).length,2,'Exact fixture anchor required');
const hook=`window.__templeComparison=(pose,waterTime)=>{
 if(!ready||state.locationId!=='LOC-TDS-WATERFALL-TEMPLE'||!renderer||!$('#fallback').hidden)throw Error('TEMPLE_NOT_READY');
 cancelAnimationFrame(frameId);camera=structuredClone(pose);
 const light=illustrativeLight(12);renderer.render(camera,waterTime,{strength:light.strength,storm:0,paused:false,locationId:state.locationId});
 drawAmbient(waterTime);
 return {pose:structuredClone(camera),stats:structuredClone(renderer.stats),sourceUnchanged:JSON.stringify(catalog)===original};
};\n`;
const fixture=source.replace(needle,hook+needle),fixturePath=join(scratch,'observer-evidence.html');
writeFileSync(fixturePath,fixture,{flag:'wx'});
let child,ws,next=0;
const pending=new Map(),errors=[],external=[];
const wait=ms=>new Promise(r=>setTimeout(r,ms));
async function until(fn,label,limit=45000){const deadline=Date.now()+limit;while(Date.now()<deadline){let v;try{v=await fn();}catch{}if(v)return v;await wait(150);}throw Error('TIMEOUT: '+label);}
function cdp(method,params={}){return new Promise((ok,fail)=>{const id=++next;const timer=setTimeout(()=>{pending.delete(id);fail(Error('CDP_TIMEOUT '+method));},30000);pending.set(id,{ok:r=>{clearTimeout(timer);ok(r);},fail:e=>{clearTimeout(timer);fail(e);}});ws.send(JSON.stringify({id,method,params}));});}
async function evalJs(expression){const r=await cdp('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true,userGesture:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result?.value;}
const click=sel=>evalJs(`(()=>{const n=document.querySelector(${JSON.stringify(sel)});if(!n||n.hidden||n.disabled)throw Error('MISSING_CONTROL');n.click();return true;})()`);
const capture=[];
const fixedUtc='2026-12-01T17:00:00.000Z',waterTime=10;
let poses,sourceRevision,gpu;
try{
 child=spawn(chrome,['--headless=new','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--no-proxy-server','--remote-debugging-port=0','--user-data-dir='+join(scratch,'chrome'),'--window-size=1440,900','--force-prefers-reduced-motion=no-preference','about:blank'],{stdio:'ignore'});
 child.on('error',e=>errors.push(e.message));
 const port=await until(()=>{const p=join(scratch,'chrome','DevToolsActivePort');return existsSync(p)?Number(readFileSync(p,'utf8').split('\n')[0]):null;},'Chrome port');
 const page=await until(async()=>{const list=await(await fetch('http://127.0.0.1:'+port+'/json/list')).json();return list.find(x=>x.type==='page'&&x.webSocketDebuggerUrl);},'page');
 ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise((ok,fail)=>{ws.addEventListener('open',ok,{once:true});ws.addEventListener('error',fail,{once:true});});
 ws.addEventListener('message',e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);if(!p)return;pending.delete(m.id);m.error?p.fail(Error(JSON.stringify(m.error))):p.ok(m.result);return;}if(m.method==='Runtime.exceptionThrown'||(m.method==='Runtime.consoleAPICalled'&&m.params.type==='error'))errors.push(m.params);if(m.method==='Network.requestWillBeSent'&&/^https?:|^wss?:/.test(m.params.request.url))external.push(m.params.request.url);});
 for(const method of ['Runtime.enable','Page.enable','Network.enable'])await cdp(method);
 await cdp('Emulation.setDeviceMetricsOverride',{width:1440,height:813,deviceScaleFactor:1,mobile:false});
 await cdp('Page.addScriptToEvaluateOnNewDocument',{source:`(()=>{const Native=Date,fixed=Native.parse(${JSON.stringify(fixedUtc)});globalThis.Date=class extends Native{constructor(...a){super(...(a.length?a:[fixed]));}static now(){return fixed;}};})()`});
 for(const variant of ['baseline','hero']){
  const url=pathToFileURL(fixturePath);url.searchParams.set('templeHero',variant==='hero'?'1':process.env.CW_TEMPLE_COMPARE_CHANNEL==='1'?'channel':process.env.CW_TEMPLE_COMPARE_PREVIOUS==='1'?'previous':'0');
  if(process.env.CW_TEMPLE_COMPARE_IMMERSION==='1'){url.searchParams.set('templeHero','1');if(variant==='hero')url.searchParams.set('templeImmersion','1');}
  if(process.env.CW_TEMPLE_COMPARE_FOREST==='1'){url.searchParams.set('templeHero','1');url.searchParams.set('templeImmersion','1');if(variant==='hero')url.searchParams.set('templeForest','1');}
  if(process.env.CW_TEMPLE_COMPARE_MASONRY==='1'){for(const k of ['templeHero','templeImmersion','templeForest'])url.searchParams.set(k,'1');if(variant==='hero')url.searchParams.set('templeMasonry','1');}
  if(process.env.CW_TEMPLE_COMPARE_CASCADE==='1'){for(const k of ['templeHero','templeImmersion','templeForest','templeMasonry'])url.searchParams.set(k,'1');if(variant==='hero')url.searchParams.set('templeCascade','1');}
  if(process.env.CW_TEMPLE_COMPARE_LANDSCAPE==='1'){for(const k of ['templeHero','templeImmersion','templeForest','templeMasonry','templeCascade'])url.searchParams.set(k,'1');if(variant==='hero')url.searchParams.set('templeLandscape','1');}
  const nav=await cdp('Page.navigate',{url:url.href});assert.ok(!nav.errorText);
  const initial=await until(async()=>{const s=await evalJs('window.__observerDebug?.stats()');return s?.frames>0&&s;},'first frame');
  assert.equal(initial.renderer,'three-webgl2');assert.equal(initial.siteLocations,23);assert.doesNotMatch(initial.gpuRenderer,/SwiftShader|Software Rasterizer|llvmpipe/i);
  gpu??=initial.gpuRenderer;assert.equal(initial.gpuRenderer,gpu);
  if(await evalJs('__observerDebug.state().phase')==='REVEALING')await click('#skipReveal');
  await until(async()=>await evalJs('__observerDebug.state().phase')==='EXPLORING','exploration');
  await click('#placesToggle');await click('[data-place="LOC-TDS-WATERFALL-TEMPLE"]');
  await wait(4000);
  assert.equal(await evalJs('__observerDebug.state().locationId'),'LOC-TDS-WATERFALL-TEMPLE');
  const rev=await evalJs('JSON.parse(document.querySelector("#catalog").textContent).sourceRevision');sourceRevision??=rev;assert.equal(rev,sourceRevision);
  if(!poses){const p=await evalJs('__observerDebug.camera()');if(process.env.CW_TEMPLE_COMPARE_IMMERSION==='1'){const a=await evalJs('__observerDebug.bindings().find(b=>b.id==="LOC-TDS-WATERFALL-TEMPLE").anchor');p.target=[a[0]-2.7,p.target[1]-.2,a[2]+1];p.distance=25;p.pitch=.20;p.yaw=.24;}poses=[p,{...p,distance:p.distance*.71,yaw:p.yaw+.46,pitch:.46},...(process.env.CW_TEMPLE_COMPARE_CHANNEL==='1'?[{...p,target:[p.target[0]-1.3,p.target[1]-1.7,p.target[2]+.5],distance:p.distance*.57,yaw:p.yaw+.22,pitch:.26}]:[])];}
  for(let i=0;i<poses.length;i++){
   const actual=await evalJs(`__templeComparison(${JSON.stringify(poses[i])},${waterTime})`);
   assert.deepEqual(actual.pose,poses[i]);assert.equal(actual.stats.waterTime,waterTime);if(process.env.CW_TEMPLE_COMPARE_IMMERSION==='1')assert.equal(actual.stats.presentation,variant==='hero'?'TEMPLE_LOCATION_CANDIDATE':'ATLAS_WORLD');if(process.env.CW_TEMPLE_COMPARE_FOREST==='1'||process.env.CW_TEMPLE_COMPARE_MASONRY==='1'||process.env.CW_TEMPLE_COMPARE_CASCADE==='1'||process.env.CW_TEMPLE_COMPARE_LANDSCAPE==='1')assert.equal(actual.stats.presentation,'TEMPLE_LOCATION_CANDIDATE');assert.equal(actual.sourceUnchanged,true);
   assert.equal(await evalJs('new Date().toISOString()'),fixedUtc);
   const shot=await cdp('Page.captureScreenshot',{format:'png',fromSurface:true,captureBeyondViewport:false});
   const bytes=Buffer.from(shot.data,'base64');assert.equal(bytes.subarray(0,8).toString('hex'),'89504e470d0a1a0a');assert.equal(bytes.readUInt32BE(16),1440);assert.equal(bytes.readUInt32BE(20),813);
   capture.push({file:variant+'-view-'+(i+1)+'.png',variant,view:i+1,bytes,pose:actual.pose,waterTime,triangles:actual.stats.triangles,drawCalls:actual.stats.drawCalls,width:1440,height:813,sha256:hash(bytes)});
  }
 }
 assert.equal(errors.length,0,JSON.stringify(errors));assert.equal(external.length,0);
 for(let i=0;i<poses.length;i++){assert.deepEqual(capture[i].pose,capture[i+poses.length].pose);assert.notEqual(capture[i].sha256,capture[i+poses.length].sha256,'No visible comparison difference');}
 mkdirSync(destination,{recursive:true});
 for(const c of capture)writeFileSync(join(destination,c.file),c.bytes,{flag:'wx'});
 const manifest={status:'CANDIDATE_NOT_APPROVED',publicationAuthorized:false,sourceRevision,observerSha256:hash(source),fixtureSha256:hash(fixture),fixtureOnlyFrameHook:true,baselineVariant:process.env.CW_TEMPLE_COMPARE_LANDSCAPE==='1'?'immersed-cascade':process.env.CW_TEMPLE_COMPARE_CASCADE==='1'?'immersed-masonry':process.env.CW_TEMPLE_COMPARE_MASONRY==='1'?'immersed-woodland':process.env.CW_TEMPLE_COMPARE_FOREST==='1'?'immersed-baseline':process.env.CW_TEMPLE_COMPARE_IMMERSION==='1'?'terrain-hero':process.env.CW_TEMPLE_COMPARE_CHANNEL==='1'?'channel-hero':process.env.CW_TEMPLE_COMPARE_PREVIOUS==='1'?'previous-hero':'default',gpu,fixedUtc,waterTime,sourceUnchanged:true,externalRequests:0,browserErrors:0,captures:capture.map(({bytes,...c})=>({...c,bytes:bytes.length}))};
 writeFileSync(join(destination,'manifest.json'),JSON.stringify(manifest,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify(manifest));
}finally{try{ws?.close();}catch{}if(child&&!child.killed){child.kill('SIGTERM');await wait(500);}rmSync(scratch,{recursive:true,force:true});}
