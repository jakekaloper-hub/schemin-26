#!/usr/bin/env node
/** Candidate-only event-to-folio adapter. No network, active LOC write, raster or release.
 * Provider truth MUST be authenticated by an upstream verifier, not an ESPN label.
 * Test mode is explicitly isolated and never produces production data.
 */
import fs from 'node:fs';
import crypto from 'node:crypto';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {isDeepStrictEqual} from 'node:util';
import {evaluateIslandTournament, ROUNDS} from './tournament_runtime.mjs';
import {drawOne,draw2026VerifiedPairing} from './draw_championship_trials.mjs';
import {evaluatePhysicalFit} from './arena_physical_affordances.mjs';
const dir=path.dirname(fileURLToPath(import.meta.url)), root=path.resolve(dir,'../..');
const read=p=>JSON.parse(fs.readFileSync(path.join(dir,p),'utf8'));
const must=(x,m)=>{if(!x)throw new Error(m);};
const has=(o,k)=>Object.hasOwn(o,k);
const text=x=>typeof x==='string'&&x.trim().length>0;
const exactKeys=(o,keys)=>o&&typeof o==='object'&&!Array.isArray(o)&&Object.keys(o).every(k=>keys.includes(k))&&keys.every(k=>has(o,k));
const unique=a=>new Set(a).size===a.length;
const eq=(a,b)=>isDeepStrictEqual(a,b);
const stable=x=>Array.isArray(x)?x.map(stable):x&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,stable(x[k])])):x;
export const digest=x=>crypto.createHash('sha256').update(JSON.stringify(stable(x)),'utf8').digest('hex');
const stamp=x=>{must(typeof x==='string'&&/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$/.test(x),'Canonical UTC timestamp required');const n=Date.parse(x);must(Number.isFinite(n)&&new Date(n).toISOString()===x,'Invalid timestamp');return n;};
const provider=o=>o.testMode===true?'TEST':'ESPN';
const expectedKind=['QUALIFICATION','PAIRING','RESULT','POOL_POLICY'];
function verifyRecord(r,kind,o){
 must(exactKeys(r,['kind','source','snapshot_id','captured_at','payload','sha256']),'Malformed evidence envelope');
 must(expectedKind.includes(kind)&&r.kind===kind,'Evidence kind mismatch');
 must(r.source===(kind==='POOL_POLICY'?(o.testMode===true?'TEST':'WORLD_TECH_ATLAS'):provider(o)),'Evidence provider mismatch');
 must(text(r.snapshot_id),'Missing evidence snapshot ID');
 stamp(r.captured_at);
 const {sha256,...body}=r;must(sha256===digest(body),'Evidence digest mismatch');
 if(o.testMode!==true){
  must(typeof o.verifyEvidence==='function','Trusted evidence verifier required; source label is insufficient');
  must(o.verifyEvidence(structuredClone(r))===true,'Trusted evidence verification failed');
 }
 return r;
}
export function sealEvidence({kind,source,snapshot_id,captured_at,payload}){
 const body={kind,source,snapshot_id,captured_at,payload};return {...body,sha256:digest(body)};
}
function qualification(r,o){
 verifyRecord(r,'QUALIFICATION',o);
 const p=r.payload;
 must(exactKeys(p,['season','league_id','qualification_locked','reseed','entrants']),'Malformed qualification payload');
 must(p.qualification_locked===true&&p.reseed===false,'Official qualification and fixed bracket lock required');
 must(Array.isArray(p.entrants)&&p.entrants.every(t=>exactKeys(t,['team_id','seed'])),'Unrecognized entrant fields');
 if(o.testMode!==true)must(p.entrants.every(t=>/^(?:[1-9]|1[0-2])$/.test(t.team_id)),'Invalid real league team ID');
 return {...p,source:r.source,snapshot_id:r.snapshot_id,fixtures:[]};
}
function ruleFor(round){const r=ROUNDS.find(x=>x.key===round);must(r,'Unknown round');return r;}
function pairing(r,q,o){
 verifyRecord(r,'PAIRING',o);const p=r.payload,rule=ruleFor(p.round);
 must(exactKeys(p,['season','league_id','round','week','qualification_sha256','fixtures']),'Malformed pairing payload');
 must(p.season===2026&&String(p.league_id)==='1417621'&&p.week===rule.week&&p.qualification_sha256===q.sha256,'Pairing source/round/qualification mismatch');
 must(stamp(r.captured_at)>=stamp(q.captured_at),'Pairing precedes qualification');
 must(Array.isArray(p.fixtures)&&p.fixtures.length===rule.slots,'Incomplete round pairing lock');
 for(const f of p.fixtures){
  must(exactKeys(f,['fixture_id','venue_candidate_id','home_id','away_id']),'Pairing must be result-free and contain only official pairing fields');
  must(text(f.fixture_id)&&text(f.home_id)&&text(f.away_id)&&f.home_id!==f.away_id&&rule.arenas.includes(f.venue_candidate_id),'Invalid pairing identity/venue');
 }
 must(unique(p.fixtures.map(f=>f.fixture_id))&&unique(p.fixtures.map(f=>f.venue_candidate_id))&&unique(p.fixtures.flatMap(f=>[f.home_id,f.away_id])),'Duplicate round fixture/venue/entrant');
 return p;
}
function pins(manifest){
 for(const p of manifest.source_pins){
  const bytes=fs.readFileSync(path.join(root,p.path));
  const h=crypto.createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex');
  must(h===p.git_blob_sha,'Template source drift: '+p.path);
 }
}
function loadTemplate(){
 const m=read('visual/POSTSEASON_2026_MEMO_PREVIS.proposal.json');
 must(m.status==='MATCHUP_NEUTRAL_PREPRODUCTION_ONLY'&&m.global_gates.qualification_locked===false&&!m.global_gates.publication,'Unexpected template authority');
 pins(m);return m;
}
const library=()=>read('OBSTACLE_LEXICON_120_V1.json').obstacles;
function poolFor(r,lock,f,o,lex){
 verifyRecord(r,'POOL_POLICY',o);
 const p=r.payload;
 must(exactKeys(p,['season','league_id','round','pairing_sha256','lexicon_sha256','venue_pools']),'Malformed pool policy');
 must(p.season===2026&&String(p.league_id)==='1417621'&&p.round===lock.payload.round&&p.pairing_sha256===lock.sha256&&p.lexicon_sha256===digest(lex),'Pool policy provenance mismatch');
 must(stamp(r.captured_at)>=stamp(lock.captured_at),'Pool approved before actual pairing lock');
 const expected=lock.payload.fixtures.map(x=>x.venue_candidate_id).sort();
 must(eq(Object.keys(p.venue_pools).sort(),expected),'Pool coverage mismatch');
 for(const id of expected){
  const ids=p.venue_pools[id];must(Array.isArray(ids)&&ids.length>0&&unique(ids)&&ids.every(x=>text(x)),'Empty or duplicate approved pool');
  for(const k of ids){const obstacle=lex.find(x=>x.id===k);must(obstacle&&evaluatePhysicalFit({obstacle,venue_id:id,round:p.round,year:2026}).eligible,'Unfit or unknown approved obstacle');}
 }
 return lex.filter(x=>p.venue_pools[f.venue_candidate_id].includes(x.id));
}
function expectedDraw(q,lock,pool,f,o){
 const lex=library(), obstacles=poolFor(pool,lock,f,o,lex);
 const fixture={id:f.fixture_id,fixture_id:f.fixture_id,year:2026,source:provider(o),provenance_snapshot:lock.snapshot_id,home_id:f.home_id,away_id:f.away_id,round:lock.payload.round,staging:{venue_id:f.venue_candidate_id}};
 if(o.testMode===true)return drawOne({fixture,obstacles,historySalt:'PUBLIC_2026_OFFICIAL_BRACKET_LOCK_'+lock.snapshot_id});
 return draw2026VerifiedPairing({fixture,sourceLock:{season:2026,league_id:'1417621',qualification_locked:true,source:'ESPN',snapshot_id:lock.snapshot_id},obstacles});
}
/** Use before any outcome is supplied. An upstream immutable precommit receipt
 * must later authenticate the draw, not just a user-supplied timestamp. */
export function prepareRoundDrawReceipts({qualification_lock:q,pairing_lock:lock,pool_policy:pool,prior_rounds=[],committed_at},o={}){
 const p=pairing(lock,q,o), base=qualification(q,o);
 // A complete prior round chain is required before a future round can draw.
 const prior=processRounds(q,prior_rounds,o);
 must(prior.nextRound===p.round,'Round draw before prior certification');
 const pending=p.fixtures.map(f=>({...f,round:p.round,week:p.week,status:'PENDING',certified:false,source:provider(o)}));
 evaluateIslandTournament({...base,fixtures:[...prior.fixtures,...pending]}, {testMode:o.testMode===true});
 must(stamp(committed_at)>=stamp(pool.captured_at)&&stamp(committed_at)>=stamp(lock.captured_at),'Draw predates pairing/pool lock');
 return p.fixtures.map(f=>{const body={kind:'DRAW_PRECOMMIT',source:o.testMode===true?'TEST':'CEREMONIAL_PRECOMMIT',fixture_id:f.fixture_id,pairing_sha256:lock.sha256,pool_sha256:pool.sha256,committed_at,ticket:expectedDraw(q,lock,pool,f,o)};return {...body,sha256:digest(body)};});
}
function resultRow(r,lock,f,draw,o){
 verifyRecord(r,'RESULT',o);const p=r.payload;
 must(exactKeys(p,['season','league_id','round','week','pairing_sha256','fixture_id','home_id','away_id','home_points','away_points','winner_id','certified','tie_break_evidence']),'Malformed result payload');
 must(p.season===2026&&String(p.league_id)==='1417621'&&p.round===lock.payload.round&&p.week===lock.payload.week&&p.pairing_sha256===lock.sha256&&p.fixture_id===f.fixture_id&&p.home_id===f.home_id&&p.away_id===f.away_id,'Result does not match frozen pairing');
 must(p.certified===true&&Number.isFinite(p.home_points)&&Number.isFinite(p.away_points)&&[f.home_id,f.away_id].includes(p.winner_id),'Invalid certified result');
 if(p.home_points===p.away_points)must(text(p.tie_break_evidence),'Tied result needs official tie-break evidence');
 else must(p.tie_break_evidence===null,'Unexpected tie-break evidence');
 must(stamp(r.captured_at)>stamp(draw.committed_at),'Result predates or equals ceremonial precommit');
 return {...f,round:p.round,week:p.week,status:'FINAL',source:provider(o),snapshot_id:r.snapshot_id,certified:true,home_points:p.home_points,away_points:p.away_points,winner_id:p.winner_id};
}
function processRounds(q,rounds,o){
 const base=qualification(q,o);let fixtures=[],nextRound='QF',priorClosure=stamp(q.captured_at);const summaries=[],ids=new Set([q.snapshot_id]),globalFixtures=new Set();
 evaluateIslandTournament(base,{testMode:o.testMode===true});
 must(Array.isArray(rounds)&&rounds.length<=3,'Invalid round sequence');
 for(const entry of rounds){
  must(exactKeys(entry,['pairing_lock','pool_policy','draw_receipts','result_locks']),'Malformed round evidence');
  const lock=entry.pairing_lock,p=pairing(lock,q,o);
  must(p.round===nextRound&&stamp(lock.captured_at)>=priorClosure,'Round is not next after certified prior round');
  must(!ids.has(lock.snapshot_id),'Duplicate evidence snapshot ID');ids.add(lock.snapshot_id);
  for(const f of p.fixtures){must(!globalFixtures.has(f.fixture_id),'Fixture reused across rounds');globalFixtures.add(f.fixture_id);}
  const pool=entry.pool_policy,draws=entry.draw_receipts,results=entry.result_locks;
  must(Array.isArray(draws)&&Array.isArray(results),'Invalid draw/result collection');
  must(draws.length===0||draws.length===p.fixtures.length,'Partial ceremonial draw commit');
  must(unique(draws.map(d=>d.fixture_id))&&unique(results.map(r=>r.payload?.fixture_id)),'Duplicate draw/result');
  must(!results.length||draws.length===p.fixtures.length,'Results without prior full draw precommit');
  if(pool!==null){poolFor(pool,lock,p.fixtures[0],o,library());must(!ids.has(pool.snapshot_id),'Duplicate evidence snapshot ID');ids.add(pool.snapshot_id);}
  must(!draws.length||pool!==null,'Draw without approved pool');
  const rows=[];
  for(const f of p.fixtures){
   const d=draws.find(x=>x.fixture_id===f.fixture_id);
   if(d){
    must(exactKeys(d,['kind','source','fixture_id','pairing_sha256','pool_sha256','committed_at','ticket','sha256']),'Malformed draw receipt');
    const {sha256,...body}=d;
    must(d.kind==='DRAW_PRECOMMIT'&&d.source===(o.testMode===true?'TEST':'CEREMONIAL_PRECOMMIT')&&sha256===digest(body)&&d.pairing_sha256===lock.sha256&&d.pool_sha256===pool.sha256,'Invalid draw precommit binding');
    must(stamp(d.committed_at)>=stamp(pool.captured_at)&&stamp(d.committed_at)>=stamp(lock.captured_at),'Draw before approved pairing/pool');
    must(eq(d.ticket,expectedDraw(q,lock,pool,f,o)),'Draw receipt not reproducible');
    if(o.testMode!==true){must(typeof o.verifyDrawPrecommit==='function'&&o.verifyDrawPrecommit(structuredClone(d))===true,'Trusted draw precommit verification required');}
   }
   const r=results.find(x=>x.payload?.fixture_id===f.fixture_id);
   if(r){must(d,'Missing draw receipt');must(!ids.has(r.snapshot_id),'Duplicate evidence snapshot ID');ids.add(r.snapshot_id);const row=resultRow(r,lock,f,d,o);fixtures.push(row);rows.push({pairing:f,draw:d,result:row,result_evidence_sha256:r.sha256});}
   else{fixtures.push({...f,round:p.round,week:p.week,status:'PENDING',certified:false,source:provider(o)});rows.push({pairing:f,draw:d||null,result:null,result_evidence_sha256:null});}
  }
  must(draws.every(d=>p.fixtures.some(f=>f.fixture_id===d.fixture_id))&&results.every(r=>p.fixtures.some(f=>f.fixture_id===r.payload?.fixture_id)),'Foreign fixture evidence');
  const state=evaluateIslandTournament({...base,fixtures},{testMode:o.testMode===true});
  const closed=rows.every(x=>x.result!==null);
  summaries.push({round:p.round,week:p.week,pairing_snapshot_id:lock.snapshot_id,pairing_sha256:lock.sha256,rows,closed,state});
  nextRound=closed?({QF:'SF',SF:'FINAL',FINAL:'COMPLETE'}[p.round]):null;
  if(closed)priorClosure=Math.max(...results.map(r=>stamp(r.captured_at)));
 }
 return {fixtures,summaries,nextRound};
}
function readOwnerPersonalization(entrants) {
 const slots=new Set(entrants.map(t=>String(t.team_id)));
 const profiles={};
 for(const team of read('ESPN_OWNER_LINEAGE_2015_2026.proposal.json').current_roster){
  const slot=String(team.current_slot);
  if(!slots.has(slot))continue;
  const file=path.join(root,'canon','characters',team.character_id,'PLAYOFF_ISLAND_2026.json');
  if(!fs.existsSync(file))continue;
  const profile=JSON.parse(fs.readFileSync(file,'utf8'));
  must(profile.character_id===team.character_id&&profile.season===2026,'Playoff profile identity mismatch');
  profiles[slot]=profile;
 }
 return profiles;
}
export function bindPostseasonIssue(bundle,{week,testMode=false,verifyEvidence,verifyDrawPrecommit}={}){
 const o={testMode,verifyEvidence,verifyDrawPrecommit},manifest=loadTemplate();
 const issue=manifest.issues.find(i=>i.week===week);must(issue,'Unknown postseason week');
 must(exactKeys(bundle,['qualification_lock','rounds']),'Malformed binding bundle');
 must(Array.isArray(bundle.rounds),'Invalid round chain');
 const baseOutput={schema:'schemin.postseason.event_folio_binding.v1',week,source_class:testMode?'SYNTHETIC_TEST_ONLY':'UPSTREAM_VERIFIED_EVIDENCE_REQUIRED',render_eligible:false,publication_eligible:false,world_writeback:false,reference_authority:'UNBOUND_APPROVED_ASSET_BYTES_REQUIRED',visual_gate:'HOLD_ATLAS_TECH_CHARACTER_ENVIRONMENT_AND_INDEPENDENT_QA'};
 let q=null,summary=null,prior=null,priorWins=[];
 if(bundle.qualification_lock!==null){
  const b=qualification(bundle.qualification_lock,o);evaluateIslandTournament(b,{testMode});
  // Project the requested issue from evidence through that round only. Never expose later data.
  const rank=ROUNDS.findIndex(r=>r.week===week);
  const all=processRounds(bundle.qualification_lock,bundle.rounds,o);
  const visible=all.summaries.filter(s=>ROUNDS.findIndex(r=>r.key===s.round)<=rank);
  priorWins=visible.filter(s=>s.week<week).flatMap(s=>s.rows.map(row=>row.result)).filter(Boolean);
  summary=visible.find(s=>s.week===week)||null;prior=visible.filter(s=>s.week<week).at(-1)||null;
  q={snapshot_id:b.snapshot_id,entrants:b.entrants,bye_team_id:b.entrants.find(x=>x.seed===1).team_id,initial_beach_eligibility_count:5,physical_attendance_verified:false};
 }else must(bundle.rounds.length===0,'Round evidence before qualification');
 const currentFacts=summary?summary.rows.map(r=>({fixture_id:r.pairing.fixture_id,venue_candidate_id:r.pairing.venue_candidate_id,home_id:r.pairing.home_id,away_id:r.pairing.away_id})):null;
 const closedFacts=summary?.closed?{results:summary.rows.map(r=>({fixture_id:r.pairing.fixture_id,home_id:r.pairing.home_id,away_id:r.pairing.away_id,home_points:r.result.home_points,away_points:r.result.away_points,winner_id:r.result.winner_id,result_snapshot_id:r.result.snapshot_id})),noncontender_eligibility_count:summary.state.beach_count,contender_team_ids:summary.state.contender_team_ids,champion:summary.state.champion,physical_attendance_verified:false}:null;
 const profiles=q&&!testMode?readOwnerPersonalization(q.entrants):{};
 const beachRoster=q&&!testMode?read('ESPN_OWNER_LINEAGE_2015_2026.proposal.json').current_roster:[];
 const beachWardrobe=beachRoster.length?read('LOSERS_BEACH_WARDROBE_2026.json'):null;
 const folios=issue.pages.map(p=>{
  let binding=null,status='HOLD_REQUIRED_EVIDENCE';
  if(p.phase){
   const r=summary?.rows.find(x=>x.pairing.venue_candidate_id===p.location_handle);
   if(r?.draw&&(p.phase!=='decisive'||r.result)){
    binding={fixture_id:r.pairing.fixture_id,home_id:r.pairing.home_id,away_id:r.pairing.away_id,pairing_snapshot_id:summary.pairing_snapshot_id,draw_receipt_sha256:r.draw.sha256,selected_obstacle_id:r.draw.ticket.selected_obstacle_id,phase:p.phase,
      // Never pass outcome or scores to opening and counterpressure.
      ...(p.phase==='decisive'?{official_result:{home_points:r.result.home_points,away_points:r.result.away_points,winner_id:r.result.winner_id,snapshot_id:r.result.snapshot_id,evidence_sha256:r.result_evidence_sha256}}:{})};
    status='CANDIDATE_EVENT_FACTS_BOUND';
   }
  }else if(p.fact_dependency==='QUALIFICATION_LOCK'&&q){binding=q;status='CANDIDATE_EVENT_FACTS_BOUND';}
  else if(p.fact_dependency==='VERIFIED_BYE'&&q){binding={bye_team_id:q.bye_team_id,qualification_snapshot_id:q.snapshot_id,match_played:false,fixture_id:null,win_awarded:false};status='CANDIDATE_EVENT_FACTS_BOUND';}
  else if(p.fact_dependency==='SF_PAIRING_LOCK'&&currentFacts){binding={pairings:currentFacts,pairing_snapshot_id:summary.pairing_snapshot_id};status='CANDIDATE_EVENT_FACTS_BOUND';}
  else if(p.fact_dependency==='FINAL_PAIRING_AND_REVEAL_LOCK'&&currentFacts){binding={pairings:currentFacts,pairing_snapshot_id:summary.pairing_snapshot_id,reveal_authorized:false};status='HOLD_CHAMPIONSHIP_REVEAL';}
  else if(p.fact_dependency===issue.round+'_RESULT_LOCK'&&closedFacts){binding=closedFacts;status='CANDIDATE_EVENT_FACTS_BOUND';}
  else if(p.fact_dependency==='HISTORICAL_RECORD'){status='USE_TIME_SCOPED_HISTORICAL_LOCATION_CONTEXT';}
  else if(p.fact_dependency==='ISSUE_COVER_LOCK'){status='HOLD_EDITORIAL_COVER_LOCK';}
  else if(p.fact_dependency==='MEMORIAL_ACCESS_AND_EDITORIAL_APPROVAL'){status='HOLD_MEMORIAL_APPROVAL';}
  const eliminated=result=>result.home_id===result.winner_id?result.away_id:result.home_id;
  const cast=p.role==='BEACH'&&binding?.results?binding.results.map(eliminated):
   binding?.home_id?[binding.home_id,binding.away_id]:
   binding?.entrants?binding.entrants.map(t=>t.team_id):
   binding?.bye_team_id?[binding.bye_team_id]:
   binding?.pairings?binding.pairings.flatMap(f=>[f.home_id,f.away_id]):
   binding?.contender_team_ids??[];
  const owner_personalization=cast.filter(id=>Object.hasOwn(profiles,id)).map(id=>{
   const {storyroom_2026,...profile}=profiles[id];
   if(!storyroom_2026)return profile;
   const direction={provenance:storyroom_2026.provenance};
   if(p.role==='BYE')direction.scene='From the bye-house public sightline, catch the owner reacting to one of the three arena reports. Keep their signature prop beside them; a bye earns no elimination trophy.';
   else if(p.role!=='BEACH')direction.scene=storyroom_2026.rounds[String(week)];
   if(binding.official_result||binding.results)direction.aftermath=storyroom_2026.aftermath;
   if(profile.character_id==='CHAR-PHILLIP-PITTS'){
    const now=binding.official_result?[{...binding.official_result,home_id:binding.home_id,away_id:binding.away_id}]:binding.results??[];
    direction.earned_logo_team_ids=[...priorWins,...now].filter(result=>result.winner_id===id).map(eliminated);
   }
   return {...profile,folio_direction:direction};
  });
  let beach_cast;
  if(beachWardrobe&&(p.role==='ARRIVAL'||p.role==='BEACH')){
   const exits=new Set([...priorWins,...(binding?.results??[])].map(eliminated));
   const entrants=new Set(q.entrants.map(t=>String(t.team_id)));
   beach_cast=beachRoster.filter(t=>!entrants.has(String(t.current_slot))||exits.has(String(t.current_slot))).map(t=>({
    character_id:t.character_id,team:t.current_team_name,wardrobe:beachWardrobe.looks_by_character[t.character_id],
    physical_attendance_verified:false
   }));
  }
  return {...(beach_cast?{beach_cast,beach_style_source:'planning/postseason/LOSERS_BEACH_WARDROBE_2026.json'}:{}),owner_personalization,folio_id:p.folio_id,role:p.role,location_handle:p.location_handle,status,binding,render_eligible:false,publication_eligible:false};
 });
 return {...baseOutput,qualification:q?{snapshot_id:q.snapshot_id}:null,round:issue.round,round_closed:summary?.closed??false,prior_round_certified:prior?.closed??false,folios};
}
