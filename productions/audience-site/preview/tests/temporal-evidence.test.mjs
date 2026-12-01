import test from 'node:test';
import assert from 'node:assert/strict';
import {runInNewContext,createContext} from 'node:vm';
import {observerClock} from '../../src/observer-weather.mjs';
import {illustrativeLight} from '../spatial.mjs';
import {verifyTemporalSceneSequence,temporalClockInstallExpression,temporalClockRestoreExpression} from '../tools/temporal-evidence.mjs';

const sample=()=>[
 {motionState:'MOVING',waterTime:1,bytes:Buffer.alloc(64,1)},
 {motionState:'MOVING',waterTime:2,bytes:Buffer.alloc(64,2)},
 {motionState:'PAUSED',waterTime:2,bytes:Buffer.alloc(64,2)},
 {motionState:'PAUSED',waterTime:2,bytes:Buffer.alloc(64,2)}
];
test('moving then visually frozen GPU frame sequence produces bounded proof',()=>{
 assert.deepEqual(verifyTemporalSceneSequence(sample()),{movingSceneChanged:true,pausedSceneHashesEqual:true});
});
test('rejects falsified moving-frame change despite clock progression',()=>{
 const s=sample();s[1].bytes=s[0].bytes;
 assert.throws(()=>verifyTemporalSceneSequence(s),/Moving GPU scene frames were identical/);
});
test('rejects paused visual drift even when water clock is frozen',()=>{
 const s=sample();s[3].bytes=Buffer.alloc(64,3);
 assert.throws(()=>verifyTemporalSceneSequence(s),/PAUSED_SCENE_VISUAL_DRIFT/);
});
test('rejects paused clock drift and reordered phase claims',()=>{
 const s=sample();s[3].waterTime=2.01;
 assert.throws(()=>verifyTemporalSceneSequence(s),/Paused water clock advanced/);
 s[3].waterTime=2;s[3].motionState='MOVING';
 assert.throws(()=>verifyTemporalSceneSequence(s),/Invalid temporal phase ordering/);
});
test('rejects absent frames and made-up water measurements',()=>{
 assert.throws(()=>verifyTemporalSceneSequence(sample().slice(0,3)),/Expected two moving and two paused/);
 const s=sample();s[0].waterTime=NaN;
 assert.throws(()=>verifyTemporalSceneSequence(s),/Missing ordinary water-clock sample/);
});

test('temporal evidence fixes only the browser Date fixture and restores native ownership',()=>{
 const context=createContext({});
 const run=source=>runInNewContext(source,context);
 run('globalThis.originalDate=Date');
 const utc='2026-12-01T12:59:59.999Z';
 assert.equal(run(temporalClockInstallExpression(utc)),utc);
 assert.equal(run('new Date().toISOString()'),utc);
 assert.equal(run('Date.now()'),Date.parse(utc));
 assert.equal(run('new Date("2026-12-01T13:00:00.001Z").toISOString()'),'2026-12-01T13:00:00.001Z');
 assert.equal(run('Date.parse("2026-12-01T13:00:00.001Z")'),Date.parse('2026-12-01T13:00:00.001Z'));
 assert.throws(()=>run(temporalClockInstallExpression(utc)),/TEMPORAL_CLOCK_ALREADY_INSTALLED/);
 assert.equal(run(temporalClockRestoreExpression()),true);
 assert.equal(run('Date===originalDate'),true);
 assert.throws(()=>run(temporalClockRestoreExpression()),/TEMPORAL_CLOCK_OWNERSHIP_LOST/);
});

test('the actual Eastern-clock lighting changes at a dawn minute boundary even with fixed water time',()=>{
 const light=utc=>{
  const c=observerClock(utc);
  return illustrativeLight(c.hour+c.minute/60).strength;
 };
 const before='2026-12-01T12:59:59.999Z',after='2026-12-01T13:00:00.001Z';
 assert.notEqual(light(before),light(after));
 const context=createContext({});
 const run=source=>runInNewContext(source,context);
 run('globalThis.wall=Date.parse('+JSON.stringify(before)+');globalThis.realDate=Date;globalThis.Date=class extends realDate{constructor(...args){super(...(args.length?args:[wall]));}static now(){return wall;}}');
 assert.equal(run(temporalClockInstallExpression(before)),before);
 run('globalThis.wall='+Date.parse(after));
 assert.equal(light(run('new Date().toISOString()')),light(before));
 assert.equal(run(temporalClockRestoreExpression()),true);
 assert.equal(light(run('new Date().toISOString()')),light(after));
});
