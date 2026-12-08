import assert from 'node:assert/strict';
import fs from 'node:fs';
import {evaluatePhysicalFit} from './arena_physical_affordances.mjs';
const read=p=>JSON.parse(fs.readFileSync(new URL(p,import.meta.url),'utf8'));
const h=read('./PLAYOFF_ISLAND_HISTORICAL_CIVILIZATION_TERRAIN_2026-12-02.proposal.json');
const topo=read('./ISLAND_CAUSEWAY_TOPOLOGY.founder_v2.json');
const lex=read('./OBSTACLE_LEXICON_120_V1.json');
const spatial=read('./ISLAND_SPATIAL_STAGE_ENGINE_V1.proposal.json');
const specs=[{"node":"IRON_QUARRY","public":"PUBLIC_CONCOURSE","finish":"STONE_FLOOR","restricted":["FOUNDING_CUT_FACE"]},{"node":"SALTWIND_STEPS","public":"PUBLIC_CONCOURSE","finish":"PROTECTED_FINISH_TERRACE","restricted":["SEA_FACE","WINDWARD_PARAPET"]},{"node":"BREAKWATER_GROUNDS","public":"PUBLIC_PROMENADE","finish":"DRY_COURT","restricted":["OUTER_SEAWALL"]},{"node":"CROWN_STAIR","public":"PUBLIC_ARCADE","finish":"CREST_COURT","restricted":["FOUNDING_MASONRY"]},{"node":"GROVE_STANDARDS","public":"PUBLIC_PATH","finish":"STANDARD_CLEARING","restricted":["ROOT_EXCLUSION_EDGE","FOREST_EDGE_BOUNDARY"]},{"node":"LAST_FIELD","public":"PUBLIC_CONCOURSE","finish":"DECISIVE_COURT","restricted":["SEALED_STAGE_RIG_FOUNDATION","NORTHERN_PERIMETER_STONE","FOUNDING_OVAL","REMEMBRANCE_THRESHOLD"]}];
const checks=[];const traceIds=new Set(),handles=new Set(),identity=new Set();let totals={features:0,links:0,shots:0,trials:0};
function check(name,fn){fn();checks.push(name)}
function reachable(start,edges,mode){let seen=new Set([start]);let prev;do{prev=seen.size;for(const e of edges.filter(e=>e.mode===mode)){if(seen.has(e.from))seen.add(e.to);if(seen.has(e.to))seen.add(e.from)}}while(prev!==seen.size);return seen}
for(const spec of specs){
 const a=read('./architecture/'+spec.node+'.architecture.proposal.json');
 const src=h.arenas.find(x=>x.node_id===spec.node), sp=spatial.permanent_round_sites.find(x=>x.id===a.venue_id);
 const f=new Map(a.features.map(x=>[x.key,x]));
 const round={QUARTERFINAL_ONLY:'QF',SEMIFINAL_ONLY:'SF',FINAL_ONLY:'FINAL'}[a.round];
 const prefix=spec.node+': ';
 check(prefix+'source identity, immutable geometry and candidate authority',()=>{
  assert.equal(a.venue_id,src.candidate_venue_id);assert.equal(a.round,src.round);assert.equal(a.first_proposed_appearance,src.first_proposed_appearance);
  assert.equal(a.active_location_id,null);assert.equal(a.status,'CANDIDATE_DESIGN_NOT_CANON_OR_RENDER_RELEASE');
  assert.deepEqual(a.geometry.axis,sp.permanent_stage_axis);assert.deepEqual(a.geometry.stage_positions,sp.stage_template);
  assert.deepEqual(a.geometry.stage_footprint,sp.normalized_stage_footprint);assert.equal(a.geometry.section_levels.length,4);
  assert.equal(a.memo_novel_binding.render_eligible,false);assert.equal(a.memo_novel_binding.publication_eligible,false);
  assert.ok(!identity.has(a.identity.architecture));identity.add(a.identity.architecture);
 });
 check(prefix+'distinct typed features and complete three layers',()=>{
  assert.ok(a.features.length>=20);assert.equal(f.size,a.features.length);for(const x of a.features){assert.ok(!handles.has(x.handle));handles.add(x.handle);assert.equal(x.handle,a.venue_id+'::'+x.key);assert.ok(x.physical&&x.civilization&&x.memory);assert.equal(x.position.length,3);assert.ok(x.position.every(Number.isFinite));assert.equal(x.status,'PROPOSED_CHILD_FEATURE_NOT_LOC')}
  for(const x of src.feature_handles)assert.ok(handles.has(x.handle));
 });
 check(prefix+'source ingress modes and graph separation',()=>{
  assert.equal(new Set(a.external_interfaces.map(x=>x.edge_id)).size,4);
  for(const e of a.external_interfaces){const r=topo.edges.find(x=>x.id===e.edge_id);assert.ok(r&&r.to===spec.node);assert.ok(r.modes.includes(e.mode==='CONTESTANT'?'contender':e.mode.toLowerCase()));assert.equal(f.get(e.entry).access,e.mode)}
  for(const e of a.internal_links){assert.ok(f.has(e.from)&&f.has(e.to));if(['PUBLIC','CONTESTANT'].includes(e.mode)){assert.equal(f.get(e.from).access,e.mode);assert.equal(f.get(e.to).access,e.mode)}}
  for(const r of ['WEST_READY_ROOM','EAST_READY_ROOM']){const seen=reachable(r,a.internal_links,'CONTESTANT');assert.ok(seen.has(spec.finish));for(const z of spec.restricted)assert.ok(!seen.has(z));}
  assert.ok(!reachable(spec.public,a.internal_links,'PUBLIC').has(spec.finish));
  const diagram=fs.readFileSync(new URL('./architecture/'+spec.node+'_PLAN_SECTION.proposal.svg',import.meta.url),'utf8');assert.ok(diagram.startsWith('<svg')&&diagram.includes('</svg>'));
 });
 check(prefix+'historical results, draws and trace anchors conserved',()=>{
  const fixtures=h.fixture_draw_trace_index.filter(x=>x.venue_id===a.venue_id);
  assert.equal(fixtures.length,a.historical_traces.length);assert.equal(new Set(a.historical_traces.map(x=>x.fixture_id)).size,fixtures.length);
  for(const q of a.historical_traces){const z=fixtures.find(x=>x.fixture_id===q.fixture_id);assert.ok(z);assert.equal(q.trace_id,z.proposed_trace.id);assert.equal(q.source_anchor,z.proposed_trace.anchor);assert.equal(q.kind,z.proposed_trace.kind);assert.deepEqual(q.draw,z.fictional_draw);assert.deepEqual(q.verified_result,{winner:z.winner,loser:z.loser});assert.ok(a.features.some(x=>x.handle===q.feature_handle));assert.equal(q.fiction_status,'UNPROMOTED');assert.ok(!traceIds.has(q.trace_id));traceIds.add(q.trace_id)}
 });
 check(prefix+'challenge fit, wrong-round rejection, no preselection',()=>{
  assert.equal(a.challenge_shortlist.length,4);for(const c of a.challenge_shortlist){const o=lex.obstacles.find(x=>x.id===c.obstacle_id);assert.ok(o);assert.equal(c.name,o.name);assert.ok(evaluatePhysicalFit({obstacle:o,venue_id:a.venue_id,round,year:2026}).eligible);assert.ok(!evaluatePhysicalFit({obstacle:o,venue_id:a.venue_id,round:round==='QF'?'SF':'QF',year:2026}).eligible);assert.equal(c.stages.length,3);assert.ok(c.features.every(k=>f.has(k)));assert.equal(c.draw_selected,false);assert.equal(c.winner,null);assert.ok(c.interlocks.length)}
 });
 check(prefix+'camera anchors and explicit environmental holds',()=>{
  assert.equal(a.camera_packets.length,5);for(const c of a.camera_packets){assert.ok(c.fixed.every(x=>f.has(x)));assert.notDeepEqual(c.position,c.target);}
  assert.ok(a.environmental_states.some(x=>/HOLD/i.test(x.action)));assert.ok(a.holds.length);
 });
 totals.features+=a.features.length;totals.links+=a.internal_links.length;totals.shots+=a.camera_packets.length;totals.trials+=a.challenge_shortlist.length;
}
check('complete six-venue historical trace census and unique features',()=>{assert.equal(traceIds.size,56);assert.equal(identity.size,6);assert.equal(totals.shots,30);assert.equal(totals.trials,24)});
check('existing coastal, tidal and grove closure rules remain operative',()=>{
 for(const [node,conditions,risk] of [['SALTWIND_STEPS',{weather:'SEVERE_WIND'},null],['BREAKWATER_GROUNDS',{tide:'STORM_SURGE'},null],['GROVE_STANDARDS',{fire_hazard:'HIGH'},'TACTICAL']]){
  const a=read('./architecture/'+node+'.architecture.proposal.json');const c=a.challenge_shortlist.find(x=>!risk||x.risk_class===risk);assert.ok(c);
  const o=lex.obstacles.find(x=>x.id===c.obstacle_id);assert.ok(!evaluatePhysicalFit({obstacle:o,venue_id:a.venue_id,round:node==='GROVE_STANDARDS'?'SF':'QF',year:2026,conditions}).eligible);
 }
});
console.log(JSON.stringify({status:'PASS',checks:checks.length,totals:{...totals,traces:traceIds.size,venues:6},details:checks,scope:'candidate source integrity, access graph and compatibility checks; no physical certification, independent Umpire signoff or release'},null,2));
