#!/usr/bin/env node
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {sealEvidence,digest,prepareRoundDrawReceipts,bindPostseasonIssue} from './postseason_event_folio_binding.mjs';
import {evaluatePhysicalFit} from './arena_physical_affordances.mjs';
const lex=JSON.parse(fs.readFileSync(new URL('./OBSTACLE_LEXICON_120_V1.json',import.meta.url),'utf8')).obstacles;
const o={verifyEvidence:r=>r.snapshot_id.startsWith('TEST-'),verifyDrawPrecommit:()=>true};
const mk=(kind,id,captured_at,payload)=>sealEvidence({kind,source:kind==='POOL_POLICY'?'WORLD_TECH_ATLAS':'ESPN',snapshot_id:id,captured_at,payload});
const q=mk('QUALIFICATION','TEST-QUAL','2026-12-15T12:00:00.000Z',{season:2026,league_id:'1417621',qualification_locked:true,reseed:false,entrants:Array.from({length:7},(_,i)=>({team_id:['8','11','12','3','5','6','2'][i],seed:i+1}))});
const pairing=(round,week,day,fixtures)=>mk('PAIRING','TEST-PAIR-'+round,'2026-12-'+day+'T12:00:00.000Z',{season:2026,league_id:'1417621',round,week,qualification_sha256:q.sha256,fixtures:fixtures.map(([fixture_id,venue_candidate_id,home_id,away_id])=>({fixture_id,venue_candidate_id,home_id,away_id}))});
const Q=pairing('QF',15,'15',[['Q1','CAND-POST-IRON-QUARRY','11','2'],['Q2','CAND-POST-SALTWIND','12','6'],['Q3','CAND-POST-BREAKWATER','3','5']]);
const S=pairing('SF',16,'22',[['S1','CAND-POST-CROWN-STAIR','8','3'],['S2','CAND-POST-GROVE','11','6']]);
const F=pairing('FINAL',17,'29',[['F1','CAND-POST-LAST-FIELD','8','6']]);
function entry(lock,prior=[],withResults=true){
 const p=lock.payload,day=lock.captured_at.slice(8,10);
 const pool=mk('POOL_POLICY','TEST-POOL-'+p.round,'2026-12-'+day+'T13:00:00.000Z',{season:2026,league_id:'1417621',round:p.round,pairing_sha256:lock.sha256,lexicon_sha256:digest(lex),venue_pools:Object.fromEntries(p.fixtures.map(f=>[f.venue_candidate_id,lex.filter(obstacle=>evaluatePhysicalFit({obstacle,venue_id:f.venue_candidate_id,round:p.round,year:2026}).eligible).slice(0,3).map(x=>x.id)]))});
 const draws=prepareRoundDrawReceipts({qualification_lock:q,pairing_lock:lock,pool_policy:pool,prior_rounds:prior,committed_at:'2026-12-'+day+'T14:00:00.000Z'},o);
 const winners={Q1:'11',Q2:'6',Q3:'3',S1:'8',S2:'6',F1:'6'};
 const results=withResults?p.fixtures.map(f=>mk('RESULT','TEST-RESULT-'+f.fixture_id,'2026-12-'+day+'T20:00:00.000Z',{season:2026,league_id:'1417621',round:p.round,week:p.week,pairing_sha256:lock.sha256,fixture_id:f.fixture_id,home_id:f.home_id,away_id:f.away_id,home_points:winners[f.fixture_id]===f.home_id?120:95,away_points:winners[f.fixture_id]===f.away_id?120:95,winner_id:winners[f.fixture_id],certified:true,tie_break_evidence:null})):[];
 return {pairing_lock:lock,pool_policy:pool,draw_receipts:draws,result_locks:results};
}
const eq=entry(Q),es=entry(S,[eq]),ef=entry(F,[eq,es]);
const full={qualification_lock:q,rounds:[eq,es,ef]};

const slotToId=Object.fromEntries(JSON.parse(fs.readFileSync(new URL('./ESPN_OWNER_LINEAGE_2015_2026.proposal.json',import.meta.url))).current_roster.map(t=>[String(t.current_slot),t.character_id]));
for(const [index,week] of [15,16,17].entries()){
 const output=bindPostseasonIssue(full,{...o,week});
 const round=full.rounds[index];
 const ids=page=>page.owner_personalization.map(p=>p.character_id);
 const beach=output.folios.find(p=>p.role==='BEACH');
 const losers=round.result_locks.map(({payload:r})=>slotToId[r.home_id===r.winner_id?r.away_id:r.home_id]);
 assert.deepEqual(ids(beach),losers);
 assert.equal(beach.beach_cast.length,[8,10,11][index]);
 assert.equal(new Set(beach.beach_cast.map(t=>t.wardrobe)).size,beach.beach_cast.length);
 assert.ok(beach.beach_cast.every(t=>t.wardrobe&&!t.physical_attendance_verified));
 assert.ok(losers.every(id=>beach.beach_cast.some(t=>t.character_id===id)));
 const early=bindPostseasonIssue({...full,rounds:full.rounds.slice(0,index)},{...o,week});
 assert.equal(early.folios.find(p=>p.role==='BEACH').beach_cast.length,[5,8,10][index]);
 if(week===15)assert.deepEqual(output.folios.find(p=>p.role==='ARRIVAL').beach_cast,early.folios.find(p=>p.role==='BEACH').beach_cast);
 assert.equal(beach.binding.physical_attendance_verified,false);
 if(week===15){
  assert.equal(output.folios.find(p=>p.role==='ARRIVAL').owner_personalization.length,7);
  assert.deepEqual(ids(output.folios.find(p=>p.role==='BYE')),[slotToId['8']]);
 }
 for(const page of output.folios.filter(p=>p.binding?.phase)){
  assert.deepEqual(ids(page),[slotToId[page.binding.home_id],slotToId[page.binding.away_id]]);
  for(const profile of page.owner_personalization){
   const d=profile.folio_direction;
   assert.ok(d.scene);
   assert.equal(!!d.aftermath,page.role==='DECISIVE');
   if(profile.character_id===slotToId['6'])assert.equal(d.earned_logo_team_ids.length,index+Number(page.role==='DECISIVE'));
  }
 }
 assert.deepEqual(output,bindPostseasonIssue({...full,rounds:full.rounds.slice(0,index+1)},{...o,week}));
}
console.log('Seven owner profiles, three rounds, phase direction, bye, earned logos and Beach casts passed.');
