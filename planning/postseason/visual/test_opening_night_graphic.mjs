import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {renderOpeningNightGraphic} from './opening_night_graphic.mjs';
import {sealEvidence, digest, prepareRoundDrawReceipts} from '../postseason_event_folio_binding.mjs';
import {evaluatePhysicalFit} from '../arena_physical_affordances.mjs';

const empty = {qualification_lock: null, rounds: []};
const waiting = renderOpeningNightGraphic(empty);
assert.equal(waiting.waiting, true);
assert.equal(waiting.publication_eligible, false);
assert.equal((waiting.svg.match(/Awaiting verified draw/g) || []).length, 3);
assert.doesNotMatch(waiting.svg, /Iron Quarry|Saltwind|Breakwater|Test entrant/);
assert.throws(() => renderOpeningNightGraphic(empty, {stage:'future'}));

const options = {testMode:true};
const entrants = Array.from({length:7}, (_, index) => ({team_id:'T' + (index + 1), seed:index + 1}));
const mark = (kind, hour, payload) => sealEvidence({kind, source:'TEST', snapshot_id:'SYNTH-' + kind,
  captured_at:'2026-12-15T' + hour + ':00:00.000Z', payload});
const identity = {season:2026, league_id:'1417621'};
const q = mark('QUALIFICATION','10',{...identity, qualification_locked:true, reseed:false, entrants});
const fixtures = [
  ['Q1','CAND-POST-IRON-QUARRY','T2','T7'],
  ['Q2','CAND-POST-SALTWIND','T3','T6'],
  ['Q3','CAND-POST-BREAKWATER','T4','T5'],
].map(([fixture_id, venue_candidate_id, home_id, away_id]) => ({fixture_id, venue_candidate_id, home_id, away_id}));
const pairing = mark('PAIRING','11',{...identity, round:'QF',week:15,qualification_sha256:q.sha256,fixtures});
const entry = {pairing_lock:pairing,pool_policy:null,draw_receipts:[],result_locks:[]};
const bundle = {qualification_lock:q, rounds:[entry]};
assert.equal(renderOpeningNightGraphic(bundle, options).waiting,true);
const lex = JSON.parse(fs.readFileSync(new URL('../OBSTACLE_LEXICON_120_V1.json',import.meta.url),'utf8')).obstacles;
const pools = Object.fromEntries(fixtures.map(f => [f.venue_candidate_id, lex.filter(obstacle =>
  evaluatePhysicalFit({obstacle,venue_id:f.venue_candidate_id,round:'QF',year:2026}).eligible).slice(0,3).map(x=>x.id)]));
entry.pool_policy = mark('POOL_POLICY','12',{...identity,round:'QF',pairing_sha256:pairing.sha256,
  lexicon_sha256:digest(lex),venue_pools:pools});
entry.draw_receipts = prepareRoundDrawReceipts({qualification_lock:q,pairing_lock:pairing,
  pool_policy:entry.pool_policy,committed_at:'2026-12-15T13:00:00.000Z'},options);
const frames = ['pairings','arenas','challenges'].map(stage => renderOpeningNightGraphic(bundle,{...options,stage}));
for (const frame of frames) {
  assert.equal(frame.publication_eligible,false);
  assert.equal((frame.svg.match(/Test entrant T/g)||[]).length,6);
  assert.match(frame.svg,/SYNTHETIC REHEARSAL/);
  assert.match(frame.svg,/Selection pending/);
  assert.doesNotMatch(frame.svg,/official_result|winner_id|home_points/);
}
assert.doesNotMatch(frames[0].svg,/Iron Quarry/);
assert.match(frames[1].svg,/Iron Quarry/);
const chosen = lex.find(item=>item.id===entry.draw_receipts[0].ticket.selected_obstacle_id).name;
assert.equal(frames[1].svg.includes(chosen),false);
assert.equal(frames[2].svg.includes(chosen),true);
assert.throws(()=>renderOpeningNightGraphic(bundle));
const corrupt = structuredClone(bundle);
corrupt.rounds[0].draw_receipts[0].ticket.selected_obstacle_id='forged';
assert.throws(()=>renderOpeningNightGraphic(corrupt,options));
if (process.argv[2]) {
  const out = path.resolve(process.argv[2]);
  fs.mkdirSync(out,{recursive:true});
  fs.writeFileSync(path.join(out,'opening-night-awaiting.svg'),waiting.svg);
  for (const frame of frames) fs.writeFileSync(path.join(out,'synthetic-'+frame.stage+'.svg'),frame.svg);
}
console.log('Verified empty, held, sequential reveal, explicit pending implements, synthetic watermark, live rejection and tamper rejection.');
