#!/usr/bin/env python3
"""Read-only independent round-one selection/QA verifier. No generation or results lock."""
import argparse
import collections
import hashlib
import itertools
import json
import re
from pathlib import Path

parser=argparse.ArgumentParser()
parser.add_argument('--repo-root',type=Path,help='Schemin-26 checkout; omit for recovered scratch layout.')
parser.add_argument('--out',type=Path,required=True)
args=parser.parse_args()
root=Path('weather-recompile/staged/planning/postseason/quarterfinals')
scope_root=Path('round-scope/staged/planning/postseason/quarterfinals')
source_root=Path('sunday-reconcile/source/planning/postseason/quarterfinals')
copy_root=Path('presentation-reset/staged/planning/postseason/quarterfinals')
if args.repo_root:
    root=scope_root=source_root=copy_root=args.repo_root/'planning/postseason/quarterfinals'
def only(r,pat):
    l=list(r.glob(pat)); assert len(l)==1,(r,pat,l);return l[0]
paths={
  'reader_scope':only(scope_root,'*SCOPE_AND_PARALLEL_SPECTATORS*json'),
  'pages':only(root,'*RECOMPILED_WEATHER_PAGE_CONTRACTS*json'),
  'intents':only(root,'*RECOMPILED_WEATHER_GENERATION_INTENTS*json'),
  'weather':only(root,'*SINGLE_DAY_DECEMBER_ATMOSPHERE*json'),
  'type_reserves':only(root,'*NATIVE_TYPE_RESERVES_2026*json'),
  'source_page_contracts':only(source_root,'*CONTINUATION_COMPILED_PAGE_CONTRACTS*json'),
  'source_intent_contracts':only(source_root,'*CONTINUATION_COMPILED_GENERATION_INTENT_PACKETS*json'),
  'copy_authority':only(copy_root,'*AUDIENCE_COPY_HIERARCHY*json')
}
def load(p):return json.loads(p.read_text())
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def blob(p):
    b=p.read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def idx(a):
    m={r['treatment_id']:r for r in a};assert len(m)==len(a);return m
src={k:load(v) for k,v in paths.items()}
scope=src['reader_scope']; pages=idx(src['pages']['records']); intents=idx(src['intents']['records'])
weather=idx(src['weather']['treatments']); typ=idx(src['type_reserves']['treatments'])
old=idx(src['source_page_contracts']['folios']); old_int=idx(src['source_intent_contracts']['records'])
copy=idx(src['copy_authority']['treatments'])
assert len(pages)==38 and all(set(x)==set(pages) for x in (intents,weather,typ,old,old_int,copy))
active=scope['main_sequence']['active_treatment_ids_internal_only']; assert len(active)==36 and len(set(active))==36
assert set(pages)-set(active)=={'P031','P032'}
assert [tid for tid in pages if tid in set(active)]==active
groups=collections.defaultdict(list)
checks=collections.Counter()
forbidden=re.compile(r'(?i)\bP\d{3}(?:-W\d+|-S\d+)?\b|\bW(?:EEK\s*)?\s*15\s*[.·_-]\s*[12]\b|\b(?:page|folio)\s+(?:no\.?\s*)?#?\d+\b')
def norm(s):return ' '.join(s.split())
def contained(out,inner):
    x,y,w,h=out;xx,yy,ww,hh=inner
    return ww>=0 and hh>=0 and xx>=x and yy>=y and xx+ww<=x+w and yy+hh<=y+h
slot_reports=[]
for tid,p in pages.items():
    i=intents[tid]; w=weather[tid]; t=typ[tid]; orig=old[tid]; oi=old_int[tid]; c=copy[tid]
    assert p['reader_slot']==i['reader_slot']==orig['reader_slot']==t['reader_slot']==w['reader_slot']
    assert p['page_role']==orig['page_role'] and p['fixture_id']==orig['fixture_id']
    assert p['branch_guard']==i['branch_guard']==orig['branch']==oi['branch_guard']==w['branch_guard']==t['branch_guard']==c['branch_guard']
    assert p['branch_guard']['actual_outcome'] is None and not p['branch_guard']['release_eligible']
    assert p['provenance']==i['source_intent_provenance']
    assert p['provenance']['source_page_contract_blob']==blob(paths['source_page_contracts'])
    assert p['provenance']['source_intent_blob']==blob(paths['source_intent_contracts'])
    assert p['provenance']['source_record_digest']==digest(orig)
    assert p['provenance']['source_intent_record_digest']==digest(oi)
    assert i['compiled_page_sha256']==digest(p)
    assert i['draft_prompt_sha256']==hashlib.sha256(i['draft_prompt'].encode()).hexdigest()
    checks['source_digest_and_binding']+=1
    assert p['allowed_ordered_visible_strings_static']==i['text_policy']['allowed_ordered_visible_strings_static']==c['allowed_ordered_visible_strings_static']
    assert p['exact_copy_slots_ordered']==c['exact_copy_slots_ordered']
    assert p['source_text_body_digest']==digest(orig['proposed_exact_copy'])
    assert c['source_exact_copy_unchanged_provenance']==orig['proposed_exact_copy']
    assert all(not forbidden.search(s) for s in p['allowed_ordered_visible_strings_static'])
    assert not forbidden.search(i['draft_prompt'])
    assert p['deterministic_data_fields_preserved']==i['text_policy']['deterministic_data_fields']==orig['deterministic_data_fields']
    assert p['actual_data_lock'] is i['text_policy']['actual_data_lock'] is None
    assert p['actual_current_result'] is i['actual_current_result'] is None
    assert p['reference_requirements']==i['reference_requirements']
    assert p['owners_present']==orig['owners_present']
    assert p['characters_present']==orig['characters_present']
    assert not p['actual_access'] and p['actual_active_location_id'] is i['active_location_id'] is None
    assert p['actual_renderer_mounts']==[] and i['actual_mount_receipt'] is i['actual_route_receipt'] is None
    assert not p['ready_for_render'] and not p['render_authorized'] and not p['release_eligible'] and p['actual_artifact'] is None
    assert not i['renderer_eligible'] and not i['render_authorized'] and not i['render_submitted'] and not i['release_eligible'] and i['artifact_receipt'] is None
    checks['exact_visible_copy_and_fact_authority']+=1
    assert p['native_geometry']==t['native_geometry']=={'width_px':1080,'height_px':1920,'aspect_ratio':'9:16'}
    assert i['expected_dimensions']=={'width':1080,'height':1920,'aspect':'9:16'}
    assert i['expected_medium']=='integrated native PNG'
    assert p['type_layout']==t
    assert p['weather_continuity']==dict(w,phase_look=src['weather']['phase_lexicon'][w['phase_id']])
    assert [x['beat_id'] for x in p['storyboard_beats']]==w['source_storyboard_beat_ids']
    checks['weather_and_shot_alignment']+=1
    actual_type={}
    reserve_count=0
    for z in t['zones']:
        bounds=z['natural_clear_field_rect_xywh_px']
        assert contained((108,108,864,1704),bounds) and z['measured_fit_within_native_108px_safe_area'],(tid,'zone')
        for k in z['blocks']:
            assert contained(bounds,k['block_rect_xywh_px']),(tid,'block outside natural field')
            assert k['copy_slot_index'] not in actual_type
            assert k['font_size_px']>=44 and k['all_line_measurements_fit']
            assert norm(' '.join(k['display_lines']))==norm(k['authoritative_text'])
            assert max(k['measured_line_advances_px'])<=k['block_rect_xywh_px'][2]
            actual_type[k['copy_slot_index']]=k['authoritative_text']
        r=z['dynamic_reserve']
        if r:
            reserve_count+=1
            assert contained(bounds,r['reserve_rect_xywh_px']),(tid,'dynamic')
            assert r['approved_dynamic_strings'] is None and r['width_fit_for_budget']
            assert r['font_size_px']>=44
            assert all(f.get('fields',{}).get('certified_winner_id') is None and f.get('fields',{}).get('away_points') is None and f.get('fields',{}).get('home_points') is None for f in p['deterministic_data_fields_preserved'])
    assert [actual_type[n] for n in range(len(actual_type))]==p['allowed_ordered_visible_strings_static']
    assert not t['render_authority'] and t['actual_raster_mobile_qa']=='NOT_PERFORMED' and t['actual_contrast_qa']=='NOT_PERFORMED'
    checks['type_measurement_containment_and_wrap']+=1
    if tid in active:
        groups[p['reader_slot']].append(p)
        slot_reports.append({'treatment_id':tid,'reader_slot':p['reader_slot'],'fixture_id':p['fixture_id'],'role':p['page_role'],'branch_guard':p['branch_guard'],'phase_id':w['phase_id'],'page_sha256':i['compiled_page_sha256'],'intent_prompt_sha256':i['draft_prompt_sha256'],'static_strings':len(p['allowed_ordered_visible_strings_static']),'dynamic_reserves':reserve_count,'storyboard_beats':len(p['storyboard_beats']),'planned_type_fit':True,'actual_raster_verified':False,'blockers':p['blockers']})
assert sorted(groups)==list(range(1,31))
assert all(len(v)==(2 if k in (11,12,20,21,29,30) else 1) for k,v in groups.items())
assert sum(x['dynamic_reserves'] for x in slot_reports)==6
assert sum(x['static_strings'] for x in slot_reports)==104
assert sum(x['storyboard_beats'] for x in slot_reports)==114
assert {r['page_role'] for r in pages.values() if r['treatment_id'] not in active}=={'BEACH_WATCH','BEACH_ARRIVALS'}
assert scope['spectator_parallel_track']['fixed_owner_appearances']==pages['P031']['owners_present']
assert scope['spectator_parallel_track']['source_dialogue_preserved_for_possible_use']==pages['P031']['allowed_ordered_visible_strings_static']
assert scope['deferred_follow_on']['source_branch_guard_unchanged']==pages['P032']['branch_guard']
assert not any(set(pages[tid]['owners_present']) & set(pages['P031']['owners_present']) for tid in active)
assert all(pages[tid]['page_role']!='BEACH_ARRIVALS' for tid in active)
assert groups[30][0]['page_role']==groups[30][1]['page_role']=='AFTERMATH'
phase_order={name:n for n,name in enumerate(src['weather']['phase_lexicon'])}
assert [phase_order[weather[tid]['phase_id']] for tid in active]==sorted(phase_order[weather[tid]['phase_id']] for tid in active)
assert all(weather[tid]['phase_id']=='EARLY_EVENING_BREAKWATER' for tid in active if pages[tid]['reader_slot'] in (28,29,30))
# Require each independent fixture's exact five clashes, same winner across the two paired treatments.
fixture_choices={'86':['11','12'],'87':['5','6'],'88':['2','3']}
fixture_report=[]
for fid,winners in fixture_choices.items():
    fp=[x for x in slot_reports if str(x['fixture_id'])==fid]
    assert collections.Counter(x['role'] for x in fp)==collections.Counter({'FACEOFF':1,'PREP_START':1,**{f'CLASH_{n}':1 for n in range(1,6)},'SIGNATURE':2,'AFTERMATH':2})
    for winner in winners:
        pair=[x for x in fp if x['branch_guard']['required_certified_winner_team_id']==winner]
        assert sorted(x['role'] for x in pair)==['AFTERMATH','SIGNATURE']
        assert all(x['branch_guard']['paired_treatment'] in {y['treatment_id'] for y in pair} and x['branch_guard']['paired_treatment']!=x['treatment_id'] for x in pair)
    fixture_report.append({'fixture_id':fid,'clashes':5,'winner_options':winners,'conditional_treatments':[[x['treatment_id'] for x in fp if x['branch_guard']['required_certified_winner_team_id']==w] for w in winners]})
for k,g in groups.items():
    if len(g)==2:
        assert g[0]['weather_continuity']['phase_id']==g[1]['weather_continuity']['phase_id']
        assert g[0]['weather_continuity']['local_direction']==g[1]['weather_continuity']['local_direction']
        assert [z['natural_clear_field_rect_xywh_px'] for z in g[0]['type_layout']['zones']]==[z['natural_clear_field_rect_xywh_px'] for z in g[1]['type_layout']['zones']]
# Full cartesian coverage, not actual result choices. Select exactly 30 slots in each hypothetical permutation.
possible=[]
for combo in itertools.product(*fixture_choices.values()):
    winners=dict(zip(fixture_choices,combo))
    stream=[]
    for tid in active:
        p=pages[tid];g=p['branch_guard']
        if g['required_certified_winner_team_id'] is None or g['required_certified_winner_team_id']==winners[str(p['fixture_id'])]:
            stream.append(tid)
    assert len(stream)==30 and [pages[tid]['reader_slot'] for tid in stream]==list(range(1,31))
    possible.append({'hypothetical_winner_team_ids_by_fixture':winners,'hypothetical_treatments_internal_only':stream,'actual_outcome':None,'release_eligible':False})
for z in (scope,src['pages'],src['intents']):
    assert z['active_generation_queue']==[] and z['actual_results'] is None and not z['release_eligible']
ref_count=sum(len(pages[tid]['reference_requirements']) for tid in active)
blockers=collections.Counter(k for tid in active for k in pages[tid]['blockers'])
manifest={
 'schema':'schemin.week15.round_one.independent_preproduction_scope_qa.v1',
 'status':'PASS_NONRENDER_SOURCE_AND_SCOPE_QA; ACTUAL_RENDER_AND_FACT_GATES_HELD',
 'baseline_commit':'1adc7108055312e8ee45bf9f6eabc3ca02d1adaa',
 'date':'2026-12-20',
 'source_pins':{k:{'repo_path':'planning/postseason/quarterfinals/'+v.name,'sha256':hashlib.sha256(v.read_bytes()).hexdigest(),'git_blob_sha':blob(v)} for k,v in paths.items()},
 'independent_record_checks':dict(checks),
 'historical_treatments_preserved':38,'historical_reader_slots':32,
 'active_candidate_treatments':36,'planned_reader_slots':30,
 'active_neutral_treatments':24,'active_conditional_treatments':12,
 'active_static_strings':104,'active_storyboard_beats':114,'active_final_score_reservations':6,
 'fixture_coverage':fixture_report, 'hypothetical_branch_combinations':possible,
 'night_scope_readability':{'phase_order_monotonic':True,'final_slots_28_29_30_actual_candidate_phase':'EARLY_EVENING_BREAKWATER','candidate_lexicon':'Blue-gray afterglow; existing oyster bounce; no new fixture. Scope overlay says final night rather than resort epilogue. For strict final nighttime intent, reconcile as winter post-dusk darker blue-black ambient with existing neutral bounce, no actual infrastructure or new light fixtures, keep both outcomes identical. Candidate overlay only; if adopted recompile all 5 records P028, P029-W2/W3, P030-W2/W3 and re-run post-certification source/type QA. No fabricated actual clock/time.'},
 'slot_manifest':slot_reports,
 'spectator_scope':{
     'P031':'ARCHIVED_PARALLEL_REACTION_BANK_ONLY; NO STANDALONE FOLIO',
     'P032':'DEFERRED FOLLOW-ON ONLY; NEVER A ROUND-ONE READER FOLIO',
     'fixed_cast_only':scope['spectator_parallel_track']['fixed_owner_appearances'],
     'post_certification_candidate_placements':[{
       'chapter':'Iron Quarry','internal_candidate_treatment':'P005','phase_id':'MIDMORNING_QUARRY',
       'suggestion':'A brief detached resort reaction still beside the existing prep sequence using at most two original nonqualifier identities if a new approved shot can avoid gear silhouettes and lettering. Duck rematch joke is optional and no quote is inserted automatically.'
     },{
       'chapter':'Saltwind Steps','internal_candidate_treatment':'P015','phase_id':'EARLY_AFTERNOON_SALTWIND',
       'suggestion':'Most promising existing public-only detached spectator pocket; a quiet editorial resort reference (not actual access or simultaneous live viewing) with the ObiWan Jacoby or Mud Dogs reaction if appropriate after the fact lock.'
     },{
       'chapter':'Breakwater Grounds','internal_candidate_treatment':'P027','phase_id':'DUSK_BREAKWATER',
       'suggestion':'Optional detached nonqualifier reaction to the comedic absurdity, using LLC only if the approved safe buoyancy can remain clear. A cutaway is not required if it competes with either fighter or target-board readability.'
     }],
     'constraints':'Concept only, not new cast/layout/shot authorization; no new copy in the whitelist, no requirement to use all five lines or any insert, no extra folios, no beach arrival, no score tracking, no implied actual broadcast, viewing, route or shared access. Keep each existing principal beat and exact copy. After certified results select only the natural inserts, separately verify original-owner reference bytes/authority and scoped public/guest role framing, then recompile changed page + intent and remeasure text geometry. If any insert compromises the hero or type, omit it.'
 },
 'remaining_gates':{
     'native_renderer':'Unqualified actual native route and subject binding; render output must pass exact 1080x1920 integrated PNG, original dimensions/hash, no stretching/cropping/padding/compositing. Actual provider evidence must satisfy Memo OS.',
     'source':'Actual reference mount receipts and character/equipment semantic C1 pending, including separately approved scoped P016/P018 and protected body sources. Candidate references do not equal mounted provider references.',
     'facts':'Actual current scores, winner selections, and per-folio fact locks remain unavailable pending independently certified scoped provider evidence, even where static labels and historical copy have source provenance. 6 conditional aftermath layouts retain empty reserve fields.',
     'scope':'Post-certification spectator insert adjudication before final changed packet compilation; no P031/P032 current folio.',
     'atlas_world_tech':'Keep current guarded world/role/access and action-effect restrictions; no inferred real venue access, operating props, world-tech/broadcast or resolved physical mechanics.',
     'visual_qa':'Type plan fits numerically; actual image OCR/order and exact copy, contrast (4.5:1 measured on actual artwork), 390px mobile proof, occlusion/legibility and hero continuity require independent raster assessment; no claim of renderer font reproduction.',
     'release':'No actual render authorization, no job, all outcome branches held. Future per-intent authorization and release QA required.',
     'blocker_counts_across_36':dict(sorted(blockers.items())),
     'candidate_reference_requirement_entries':ref_count
 },
 'actual_results':None,'active_generation_queue':[],'render_authorized':False,'release_eligible':False
}
args.out.parent.mkdir(parents=True,exist_ok=True)
args.out.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:manifest[k] for k in ('status','independent_record_checks','historical_treatments_preserved','active_candidate_treatments','planned_reader_slots','active_static_strings','active_storyboard_beats','active_final_score_reservations')}))
