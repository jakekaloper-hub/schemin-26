import {readFileSync} from "node:fs";
const read=(name)=>JSON.parse(readFileSync(new URL(name,import.meta.url),"utf8"));
const d=read("./R2_APPROVED_27_FOLIO_CONTRACT.json");
const base=read("./R2_FLATPLAN_AND_MANUSCRIPTS.json");
const refs=Object.fromEntries(base.pages.flatMap(p=>p.reference_assets.map(r=>[r.id,r.sha256])));
const validate=(x)=>{
const errors=[];const check=(b,m)=>{if(!b)errors.push(m)}; const pages=x.pages;
check(x.reader_count===27&&pages.length===31,"count mismatch");
check(new Set(pages.map(p=>p.id)).size===31,"duplicate treatment");
check([...new Set(pages.map(p=>p.slot))].join(",")===Array.from({length:27},(_,i)=>i+1).join(","),"reader order");
const shots=pages.flatMap(p=>p.shots);check(shots.length===91&&new Set(shots.map(s=>s.beat_id)).size===91,"shot count or ID");
const branchSlots=[12,13,22,23];
for(const p of pages){
check(p.render_authorized===false&&p.release_eligible===false&&p.page_state==="CONTRACTED_HELD",p.id+" render gate");
check(p.output.width===1080&&p.output.height===1920&&p.output.format==="PNG"&&p.output.visible_folio_number===false,p.id+" format");
check(p.shots.length===(p.slot===1?1:3)&&new Set(p.shots.map(s=>s.direction)).size===p.shots.length,p.id+" shots");
check(p.exact_static_copy.length>=3&&p.mobile_copy_word_count<=p.layout.mobile_copy_budget_words,p.id+" copy");
check(!p.exact_static_copy.some(s=>/R2-P\d|CERTIFIED_SCORE|\{\{/.test(s)),p.id+" internal text");
check(p.continuity_in&&p.continuity_out&&p.nonprinting_manuscript,p.id+" page continuity");
check(p.encounter.active_location_id===null,p.id+" active LOC");
for(const r of p.reference_assets)check(refs[r.id]===r.sha256,p.id+" ref hash "+r.id);
for(const s of p.shots){
check(s.feature_bindings.every(b=>b.candidate_venues.length&&b.candidate_venues.every(v=>x.source_pins.architecture.find(z=>z.venue_id===v)?.features.includes(b.key))),s.beat_id+" invalid feature");
if(s.contact){const f=x.gate_states;const legal=p.venue_candidate==="CAND-POST-CROWN-STAIR"?["MID_LEVEL_COURT","UPPER_SCORING_LANDING","CREST_COURT"]:p.venue_candidate==="CAND-POST-GROVE"?["SHELTERED_MARKER_TERRACE","STANDARD_CLEARING"]:[];check(s.feature_keys.length>0&&s.feature_keys.every(k=>legal.includes(k)),s.beat_id+" illegal contact");}
}
if(branchSlots.includes(p.slot)){check(p.winner_team_id&&p.condition==="CERTIFIED_ESPN_W16_WINNER_"+p.winner_team_id,p.id+" branch");}
else check(!p.winner_team_id,p.id+" unexpected winner");
if([13,23].includes(p.slot)){check(p.scoreproof?.values===null&&p.scoreproof?.render_empty===false,p.id+" scores");check(p.scoreproof?.labels.join("|")===(p.slot===13?"His Majesty’s Blood|Dr. Duckhook":"Slob on my Dobb|Three Dreaded Snake"),p.id+" official label");}
if(p.slot>=24)check(p.condition==="BOTH_SEMIFINALS_CERTIFIED",p.id+" closure finality");
}
const paths=[];for(const crown of [8,12])for(const grove of [3,6]){const s=pages.filter(p=>!p.winner_team_id||p.winner_team_id===(p.slot<=13?crown:grove));check(s.length===27&&new Set(s.map(p=>p.slot)).size===27&&s.reduce((n,p)=>n+p.shots.length,0)===79,"branch path "+crown+"/"+grove);paths.push({crown,grove,folios:s.length,shots:s.reduce((n,p)=>n+p.shots.length,0),hypothetical:true,ids:s.map(p=>p.id)});}
check(x.render_authorized===false&&x.release_eligible===false&&x.gate_states.official_draw_selected===null,"top-level holds");
return {errors,paths};};
const valid=validate(d);
const cases=[
["duplicate slot",x=>x.pages[1].slot=1],
["wrong PNG dimensions",x=>x.pages[0].output.width=864],
["stair combat",x=>{let s=x.pages.find(p=>p.slot===5).shots[1];s.feature_keys=["PARALLEL_STAIR_LANES"];s.feature_bindings=[{key:"PARALLEL_STAIR_LANES",candidate_venues:["CAND-POST-CROWN-STAIR"]}]}],
["Pitts reference mutation",x=>x.pages.find(p=>p.slot===14).reference_assets[2].sha256="wrong"],
["branch mismatch",x=>x.pages.find(p=>p.slot===13&&p.winner_team_id===8).winner_team_id=12],
["fabricated score",x=>x.pages.find(p=>p.slot===13).scoreproof.values=["100","99"]],
["early render authorization",x=>x.pages[0].render_authorized=true],
["wrong location feature",x=>x.pages.find(p=>p.slot===16).shots[1].feature_bindings=[{key:"MID_LEVEL_COURT",candidate_venues:["CAND-POST-GROVE"]}]],
["provider label drift",x=>x.pages.find(p=>p.slot===23).scoreproof.labels[0]="Slob on my Dobbs"],
["premature closure",x=>delete x.pages.find(p=>p.slot===27).condition]];
const negative=cases.map(([name,mutate])=>{const c=structuredClone(d);mutate(c);const errors=validate(c).errors;return {name,rejected:errors.length>0,errors}});
console.log(JSON.stringify({status:valid.errors.length||negative.some(t=>!t.rejected)?"FAIL":"PASS_SOURCE_CONTRACT_ONLY",positive:valid,negative},null,2));
if(valid.errors.length||negative.some(t=>!t.rejected))process.exitCode=1;
