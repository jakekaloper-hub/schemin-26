/** Translate the gateway's sanitized observation into unsigned evidence candidates.
 * A trusted custodian must compare to the authenticated capture and attest each record.
 * Venue assignment is supplied separately by Atlas authority, never inferred from team or score.
 */
import {sealEvidence,digest} from './postseason_event_folio_binding.mjs';
import {ROUNDS} from './tournament_runtime.mjs';
const must=(x,m)=>{if(!x)throw Error(m);};
const eq=(a,b)=>digest(a)===digest(b);
export function prepareEvidenceCandidates(capture,{qualification_lock=null,pairing_locks=[],venue_assignments={}}={}){
 must(capture?.schema==='schemin.postseason.gateway_observation.v1'&&capture.source==='DIRECT_ESPN_VIA_EXISTING_DATA_GATEWAY'&&capture.signed_evidence===false&&capture.release===false,'Invalid gateway observation envelope');
 must(/^[a-f0-9]{64}$/.test(capture.raw_payload_sha256),'Missing capture digest');
 const o=capture.observation;
 must(o?.league_id==='1417621'&&o.season===2026&&o.regular_weeks===14&&o.playoff_count===7&&o.reseed===false&&o.team_count===12,'Wrong source format');
 const prefix='ESPN-CAPTURE-'+digest(capture);
 const make=(kind,suffix,payload)=>sealEvidence({kind,source:'ESPN',snapshot_id:prefix+'-'+suffix,captured_at:capture.captured_at,payload});
 const out={status:'UNSIGNED_CANDIDATES_REQUIRE_CUSTODIAN_ATTESTATION',capture_sha256:digest(capture),qualification:null,pairings:[],results:[],holds:[],render_eligible:false,publication_eligible:false};
 if(!o.qualification){must(!o.rounds.length,'Round data without qualification');out.holds.push(...o.holds);return out;}
 must(o.current_matchup_period>14&&o.latest_scoring_period>14,'Qualification before regular season closure');
 out.qualification=make('QUALIFICATION','QUAL',o.qualification);
 if(qualification_lock)must(eq(qualification_lock.payload,o.qualification),'Frozen qualification differs from current provider observation');
 const q=qualification_lock||out.qualification;
 for(const r of o.rounds){
  const rule=ROUNDS.find(x=>x.key===r.round&&x.week===r.week);
  must(rule&&r.pairings.length===rule.slots,'Invalid observed pairing field');
  const existing=pairing_locks.find(x=>x.payload?.round===r.round);
  let lock=existing;
  if(existing){
   must(existing.payload.qualification_sha256===q.sha256&&existing.payload.week===r.week,'Frozen pairing references other qualification');
   const actual=existing.payload.fixtures.map(({fixture_id,home_id,away_id})=>({fixture_id,home_id,away_id})).sort((a,b)=>a.fixture_id.localeCompare(b.fixture_id));
   must(eq(actual,[...r.pairings].sort((a,b)=>a.fixture_id.localeCompare(b.fixture_id))),'Provider changed frozen pairing; review required');
  } else {
   if(!qualification_lock){out.holds.push(r.round+'_QUALIFICATION_ATTESTATION_REQUIRED');continue;}
   const choices=venue_assignments[r.round];
   if(!choices){out.holds.push(r.round+'_ATLAS_VENUE_ASSIGNMENT_REQUIRED');continue;}
   must(Object.keys(choices).length===r.pairings.length,'Incomplete venue assignment');
   const fs=r.pairings.map(f=>({...f,venue_candidate_id:choices[f.fixture_id]}));
   must(fs.every(f=>rule.arenas.includes(f.venue_candidate_id))&&new Set(fs.map(f=>f.venue_candidate_id)).size===fs.length,'Invalid or duplicate venue assignment');
   lock=make('PAIRING',r.round+'-PAIR',{season:2026,league_id:'1417621',round:r.round,week:r.week,qualification_sha256:q.sha256,fixtures:fs});
   out.pairings.push(lock);
  }
  if(!existing&&r.result_candidates.length){out.holds.push(r.round+'_PRE_RESULT_PAIRING_AND_DRAW_PROVENANCE_REQUIRED');continue;}
  for(const result of r.result_candidates){
   const f=lock.payload.fixtures.find(x=>x.fixture_id===result.fixture_id);
   must(f&&f.home_id===result.home_id&&f.away_id===result.away_id&&result.certified_candidate===true,'Observed result does not match original pairing');
   must(o.latest_scoring_period>r.week&&(o.current_matchup_period>r.week||r.week===17),'Result before source settlement');
   out.results.push(make('RESULT',r.round+'-'+result.fixture_id,{season:2026,league_id:'1417621',round:r.round,week:r.week,pairing_sha256:lock.sha256,fixture_id:f.fixture_id,home_id:f.home_id,away_id:f.away_id,home_points:result.home_points,away_points:result.away_points,winner_id:result.winner_id,certified:true,tie_break_evidence:result.tie_break_evidence}));
  }
 }
 out.holds.push(...o.holds);
 return out;
}
