#!/usr/bin/env python3
"""Compile non-executable candidate page and generation packets from source-pinned layers.
Resolve ONLY presentation, editorial source selection and scoped weather; retain hard holds.
Run from workspace root. --weather and --type-overlay are the independent reviewed workstream inputs.
"""
import argparse, collections, copy, hashlib, json, re
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--weather',required=True,type=Path)
p.add_argument('--type-overlay',required=True,type=Path)
p.add_argument('--out',required=True,type=Path)
p.add_argument('--repo-root',type=Path,help='Checked-out Schemin-26 repo root; source files resolved from canonical planning directory. Omit only for recovered scratch source layout.')
args=p.parse_args()
root=Path('sunday-reconcile/source/planning/postseason/quarterfinals')
des=Path('presentation-reset/staged/planning/postseason/quarterfinals')
story=Path('story-resume/staged/planning/postseason/quarterfinals')
gear=Path('gear-lock/staged/planning/postseason/quarterfinals')
if args.repo_root is not None:
    root=des=story=gear=args.repo_root/'planning/postseason/quarterfinals'
def find(base,pattern):
    files=list(base.glob(pattern))
    assert len(files)==1,(base,pattern,files)
    return files[0]
def load(path):return json.loads(path.read_text())
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def blob(path):
    b=path.read_bytes()
    return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def index(items):return {x['treatment_id']:x for x in items}
def rows(a):
    for k in ['treatments','records','folios','per_treatment','layouts','weather_by_treatment']:
        if isinstance(a.get(k),list): return a[k]
        if isinstance(a.get(k),dict): return [dict(v,treatment_id=k) for k,v in a[k].items()]
    raise ValueError(list(a))
paths={
 'historical_page_contracts':find(root,'*CONTINUATION_COMPILED_PAGE*'),
 'historical_generation_intents':find(root,'*CONTINUATION_COMPILED_GENERATION*'),
 'source_reconciliation':find(root,'*source_selection_reconciliation*'),
 'role_overlay':find(root,'*209_EDITORIAL_ROLE*'),
 'exact_copy':find(des,'*AUDIENCE_COPY*'),
 'shot_layout':find(des,'*SHOT_AND_LAYOUT*'),
 'visual_direction':find(des,'*ROUND_ONE_VISUAL_DIRECTION*'),
 'story_quarry_saltwind':find(story,'*IRON_QUARRY*json'),
 'story_breakwater_beach':find(story,'*BREAKWATER*json'),
 'approved_gear':find(gear,'*EXACT_GEAR_APPEARANCE*'),
 'weather':args.weather,
 'type_geometry':args.type_overlay,
 'native_gate':find(des,'*RENDERER_AND_PRESENTATION_QA*')
}
sources={k:{'repo_path':'planning/postseason/quarterfinals/'+v.name,'git_blob_sha':blob(v)} for k,v in paths.items()}
base=load(paths['historical_page_contracts']); intentions=load(paths['historical_generation_intents'])
a=index(load(paths['exact_copy'])['treatments']); art=index(load(paths['shot_layout'])['treatments'])
weather_artifact=load(args.weather); w=index(rows(weather_artifact)); t=index(rows(load(args.type_overlay)))
pages=index(base['folios']); intents=index(intentions['records'])
s=index(load(paths['story_quarry_saltwind'])['storyboards']+load(paths['story_breakwater_beach'])['treatments'])
recon=load(paths['source_reconciliation'])['per_treatment_reconciliation']
gears=load(paths['approved_gear'])['approved_equipment_appearance']
assert len(pages)==38 and all(set(x)==set(pages) for x in [a,art,w,t,intents,s])
assert len(set(x['reader_slot'] for x in pages.values()))==32
# These exact old sources are provenance, not prompt input. Do not leak private page or issue labels.
forbidden=re.compile(r'(?i)\bP\d{3}(?:-W\d+|-S\d+)?\b|\bW(?:EEK\s*)?\s*15\s*[.·_-]\s*[12]\b|\b(?:page|folio)\s+(?:no\.?\s*)?#?\d+\b')
def private_scrub(value):
    value=re.sub(r'(?i)\bP\d{3}(?:-W\d+|-S\d+)?\b','the adjacent story moment',str(value))
    value=re.sub(r'(?i)\bW(?:EEK\s*)?\s*15\s*[.·_-]\s*[12]\b','the playoff round',value)
    value=re.sub(r'(?i)\b(?:page|folio)\s+(?:no\.?\s*)?#?\d+\b','the story moment',value)
    value=re.sub(r'\bHMB\b','His Majesty’s Blood',value)
    return value
def string_chunks(x,keys):
    return [str(x[k]) for k in keys if isinstance(x.get(k),str) and x[k].strip()]
def shots(x):
    if 'shot_flow' in x:
        return [{'beat_id':b['shot_id'],'scene_instruction':b['visual_story_beat'],'lens':b.get('lens_or_angle_intent'),'importance':b.get('composition_priority')} for b in x['shot_flow']]
    return [{'beat_id':b['id'],'scene_instruction':b['depicted_action_or_reaction'],'lens':b.get('shot_size_or_design'),'importance':b.get('story_function')} for b in x['previsualization_beats']]
def role_constraints(x):
    return [{'handle':r['handle'],'role':r['role'],'layers':r['layers'],'constraint':r['editorial_constraint'],'source':r['source'],'source_blob':r['source_blob'],'physical_access_authorized':False} for r in x['source_matrix_editorial_components']]
def gear_ref(g):
    return {'character_id':g['character_id'],'expected_reference_id':g['appearance_record_id'],'sha256':g['sha256'],'filename':Path(g['repository_path']).name,'source_selector':g['repository_path'],'git_blob_sha':g['git_blob_sha'],'scope':'approved exact visible appearance only; detached non-scoring editorial vignette; not renderer authorization','semantic_status':'INDEPENDENT_EQUIPMENT_C1_AND_ACTUAL_MOUNT_PENDING','actual_mount':None}
page_records=[]; intent_records=[]
for tid,b in pages.items():
    old=intents[tid]; cp=a[tid]; ar=art[tid]; wx=w[tid]; tx=t[tid]; st=s[tid]; overlay=recon.get(tid,{})
    assert b['branch']==old['branch_guard']==cp['branch_guard']==ar['branch_guard']
    assert b['branch']['actual_outcome'] is None and not b['branch']['release_eligible']
    assert cp['source_exact_copy_unchanged_provenance']==b['proposed_exact_copy']
    visible=cp['allowed_ordered_visible_strings_static']
    assert not any(forbidden.search(x) for x in visible)
    # Keep all old fact definitions and dependencies, source locks, access holds, cast.
    # Dec 20 equipment ledger supersedes obsolete candidate approval status only.
    refs=copy.deepcopy(overlay.get('reference_requirements',old['reference_requirements']))
    scoped_gear=[]
    if tid in ('P016','P018'):
        scoped_gear=[gear_ref(g) for g in gears]
        refs += scoped_gear
    if tid.startswith(('P013','P014','P015','P016','P017','P018','P019','P020','P021')):
        assert all(not (r.get('character_id')=='CHAR-WILSON-LOOK' and r.get('expected_reference_id','').startswith('REGISTERED_PRIMARY')) for r in refs)
    source_shots=shots(st)
    assert [x['beat_id'] for x in source_shots]==ar['source_storyboard_beat_ids'],tid
    source_ref={'source_page_contract_blob':sources['historical_page_contracts']['git_blob_sha'],'source_intent_blob':sources['historical_generation_intents']['git_blob_sha'],'source_treatment_id':tid,'source_record_digest':digest(b),'source_intent_record_digest':digest(old)}
    visual_delta=overlay.get('gear_visual_delta',overlay.get('visual_delta'))
    # Only new copy and coherent art fields form the visual draft. Never concatenate historical draft_prompt.
    # Weather workstream payload supplied as a compact textual projection, with full structured continuity in page records.
    phase=weather_artifact['phase_lexicon'][wx['phase_id']]
    wxtext=' '.join(phase[k] for k in ('light','air','wind'))+' '+wx['local_direction']
    assert wxtext.strip(),(tid,wx)
    # Type reserve instructions carry exact static text separately, not copied from stale candidate zones.
    rects=tx.get('copy_pockets',tx.get('rectangles',tx.get('zones',tx.get('pockets',tx.get('copy_zones',[])))))
    # Include numeric geometry as technical metadata, not visual words, and concise safe instruction for prompt.
    layout_instruction=' '.join(string_chunks(tx,['composition_instruction','layout_instruction','layout_direction','art_direction','geometry_instruction','design_note','composition_rationale','reserve_description','layout_description']))
    if rects:
        layout_instruction=' '.join(z.get('region','')+': '+z.get('protected_staging','') for z in rects)
    if not layout_instruction:
        layout_instruction='Keep text within the measured layout pockets specified by the companion type contract; use low-detail natural surfaces without blocking characters.'
    promptparts=[
      'Create one original, integrated cinematic editorial portrait PNG at native 1080 × 1920 pixels, exact 9:16. Use the supplied authorized character reference images faithfully after source verification. One dominant hero moment and only necessary editorial inserts. No pasted-on panels, ornament or generic gilded frames.',
      'Visual composition: '+ar['hero_composition'],
      'Textiles, material and palette: '+ar['textiles_material_lighting'],
      'Cinematic color finishing: maintain readable shadow detail, controlled midtone contrast, neutral cool whites, soft highlight rolloff and gentle atmospheric depth. Preserve the approved character-specific colors and arena palette; retain subject separation through motivated light, no generic warm gold wash, crushed shadows, clipped highlights, artificial bloom, fog over lettering or aggressive texture/noise. Treat light as continuous time, not a filter applied in post.',
      'Single cold maritime December day: '+wxtext,
      'Narrative and continuity: '+ar['narrative_and_continuity'],
      'Storyboard action and reaction (all beats integrated into this composition, not separate images): '+' '.join(z['scene_instruction'] for z in source_shots),
      'Protect natural type space: '+ar['type_reserve']+' '+layout_instruction+' Keep lettering 108 pixels inside each edge; use a restrained, readable editorial hierarchy. Art and typography coexist; never cover bodies, faces, props, or story-critical movement.',
      'Separate any different venue, private/public role or metaphorical framing using an unmistakable editorial separation, never a literal physical route, access permission, live transmission or verified geometry. Weather affects texture and light only, never scores or approved challenge surface conditions. Keep the fictional sporting action nonfatal, symbolic and non-graphic; no real injuries, operational weapon technique or actual punishment.',
    ]
    if visual_delta:
        if tid in ('P013','P014','P015','P017','P019','P020-W5','P020-W6','P021-W5','P021-W6'):
            promptparts.append('Scoped editorial continuity: keep neutral scored implements and the approved body-reference equipment. Iconic axe and trident stay secured off-trial when required by the source scene; preserve book, rock and anatomical forms. New equipment concepts remain planning-only outside the specifically approved detached gear intercuts; do not depict them here.')
        else:promptparts.append('Approved scoped editorial continuity: '+visual_delta)
    if scoped_gear:
        promptparts.append('Protect the approved separate exact equipment reference appearances in the detached non-scoring vignette; preserve four hooves and one tail for Wilson Look, two humanoid legs for Phillip Pitts, two separate jeweled daggers with green-leather sheaths and secured axe harness. No reverse-side attachment details invented. Return to neutral scored implements and unchanged shared state.')
    if 'CHAR-JORDAN-HOLLINGSHEAD' in b['characters_present']:
        promptparts.append('Jordan Hollingshead retains approved clean-shaven face with handlebar moustache, Ole Miss identity rather than Georgia imagery, and the approved outfit/props. No generic armor or costume substitution.')
    if b['branch']['mode']!='SHARED_OUTCOME_NEUTRAL':
        promptparts.append('This conditional depiction remains unavailable until certified result selection, fact lock and cast resolution; show no unverified score, winner name, arrival or result label.')
    promptcontent='\n'.join(private_scrub(z) for z in promptparts)
    # New public text whitelist and atmospheric authority override stale prose instructions.
    if cp['public_title'] is None:
        promptcontent=promptcontent.replace('locked title, teams and exact dialogue readable','only authorized team labels and exact dialogue readable').replace('Preserve exact title and existing dialogue','Preserve exact approved dialogue and certified data only')
    if tid in ('P013','P014','P015','P017','P019','P020-W5','P020-W6','P021-W5','P021-W6'):
        # The exact new shield and dagger appearance is scoped only to the two approved detached gear intercuts.
        promptcontent=promptcontent.replace('green leather sheaths','green leather accents').replace('without covering shield or sheaths','without covering body harness').replace('axe/shield','axe').replace('trident/rock/stowed daggers','trident and rock').replace('axe/shield/trident/dagger gear','axe and trident gear').replace('trident/dagger gear','trident gear').replace('no additional approved-only shield/dagger appearance outside the adjacent story moment/the adjacent story moment','no additional gear appearance outside the source-authorized intercuts')
        promptcontent=re.sub(r'(?i)(?:,|;| and) (?:two separate green-leather sheaths with emerald/ruby pommels|shield secure|two sheathed daggers|dual gold daggers remain separately sheathed|Daggers remain sheathed, separate green-leather waist sheaths, emerald/ruby pommels)', '', promptcontent)
        promptcontent=promptcontent.replace('Pitts’s trident and two gold elvish-inspired daggers with distinct emerald and ruby gem pommels, each in its own custom green-leather waist sheath, no fused sheaths, no extra arms','Pitts’s trident and rock, no extra arms').replace('battle shield carried/stowed visibly secure','axe harness visibly secure').replace('all iconic axe/trident/dagger gear','all iconic axe and trident gear').replace('Daggers remain sheathed, separate green-leather waist sheaths, emerald/ruby pommels','No newly scoped gear visible').replace('Pitts’s two separate green-leather sheaths with emerald/ruby pommels, trident secure','Pitts’s trident secure')
        promptcontent += '\nDo not show newly scoped shield or twin jeweled dagger appearances in this treatment. Their exact future appearance requires separate per-intent scope, source and C1 review.'
    if tid=='P003':
        promptcontent=promptcontent.replace('clear window/light outside copy','reflected cold light outside copy').replace('keep champion silhouette and window clear','keep champion silhouette and reflected-light edge clear')
    # No private IDs or removed title/masthead are positive render instructions; allowed visible copy is exact only.
    promptcontent+='\nRender only the following exact audience text, in listed order; do not add any other letterforms, labels, numbering, ornamental lettering or filler. Pending data has no visible placeholder; it must be resolved and the prompt recompiled before a real job.\n'+'\n'.join(visible)
    assert not forbidden.search(promptcontent),(tid,forbidden.search(promptcontent))
    blockers=list(dict.fromkeys(old['blockers']+overlay.get('blockers',[])+['NATIVE_RENDERER_ORIGIN_AND_SUBJECT_BINDING_UNQUALIFIED','INDEPENDENT_RASTER_QA_NOT_PERFORMED','SCOPED_ACTUAL_RENDER_AUTHORIZATION_PENDING']))
    if tid in ('P013','P014','P015','P017','P019','P020-W5','P020-W6','P021-W5','P021-W6'):
        blockers=[x for x in blockers if x!='HOLD_REVISED_SHIELD_DAGGER_SCOPED_APPEARANCE_AND_EQUIPMENT_C1']+['NEW_GEAR_NOT_IN_CURRENT_INTENT_SCOPE_NO_DEPICTION_WITHOUT_SEPARATE_REVIEW']
    if scoped_gear:
        blockers=[x for x in blockers if x!='HOLD_REVISED_SHIELD_DAGGER_SCOPED_APPEARANCE_AND_EQUIPMENT_C1']+['HOLD_APPROVED_SCOPED_GEAR_INDEPENDENT_EQUIPMENT_C1_AND_ACTUAL_MOUNT']
    # Source names, old feature/constraint details, cast and data remain exact in private metadata.
    resolved_page={
      'treatment_id':tid,'reader_slot':b['reader_slot'],'page_role':b['page_role'],'fixture_id':b['fixture_id'],'provenance':source_ref,
      'branch_guard':b['branch'],'actual_current_result':None,'public_title':cp['public_title'],'allowed_ordered_visible_strings_static':visible,
      'exact_copy_slots_ordered':cp['exact_copy_slots_ordered'],'source_text_body_digest':digest(b['proposed_exact_copy']),
      'deterministic_data_fields_preserved':cp['deterministic_data_fields_preserved'],'actual_data_lock':None,'fact_dependencies':b['fact_dependencies'],
      'native_geometry':cp['native_geometry'],'weather_continuity':dict(wx,phase_look=phase),'type_layout':tx,'design_family':ar['design_family'],
      'hero_composition':ar['hero_composition'],'type_reserve':ar['type_reserve'],'textiles_material_lighting':ar['textiles_material_lighting'],'narrative_and_continuity':ar['narrative_and_continuity'],
      'storyboard_beats':source_shots,'owners_present':b['owners_present'],'characters_present':b['characters_present'],
      'candidate_world_location_id':old['candidate_location_id'],'feature_handles':ar['source_feature_handles'],
      'role_components':role_constraints(ar),'guarded_additive_editorial_references':ar['guarded_additive_editorial_references'],
      'reference_requirements':refs,'actual_renderer_mounts':[],'actual_active_location_id':None,'actual_access':False,
      'source_selection_delta':visual_delta,'source_reconciliation_key':tid if overlay else None,'dynamic_cast_selector':None if tid!='P032' else {'original_selector':old['dynamic_cast_selector'],'scoped_conditional_appearances':overlay.get('dynamic_cast_selector.conditional_scoped_standalone_appearances'),'selected':None},
      'blockers':blockers,'ready_for_render':False,'render_authorized':False,'actual_artifact':None,'release_eligible':False
    }
    page_records.append(resolved_page)
    intent_records.append({
      'treatment_id':tid,'reader_slot':b['reader_slot'],'generation_intent_id':old['generation_intent_id'],
      'compiled_page_sha256':digest(resolved_page),'source_intent_provenance':source_ref,
      'expected_dimensions':{'width':1080,'height':1920,'aspect':'9:16'},'expected_medium':'integrated native PNG',
      'branch_guard':b['branch'],'actual_current_result':None,
      'text_policy':{'allowed_ordered_visible_strings_static':visible,'proposed_exact_furniture':[],'actual_data_lock':None,'deterministic_data_fields':cp['deterministic_data_fields_preserved'],'public_title':cp['public_title'],'type_layout_ref':tid,'private_identifiers_not_prompt_text':True},
      'draft_prompt':promptcontent,'draft_prompt_sha256':hashlib.sha256(promptcontent.encode()).hexdigest(),
      'reference_requirements':refs,'actual_mount_receipt':None,'actual_route_receipt':None,
      'candidate_location_id':old['candidate_location_id'],'active_location_id':None,'guarded_role_ref':tid,
      'source_weather_ref':tid,'source_type_ref':tid,'blockers':blockers,
      'renderer_eligible':False,'render_authorized':False,'render_submitted':False,'artifact_receipt':None,'release_eligible':False
    })
assert len(page_records)==len(intent_records)==38
assert sum(len(x['storyboard_beats']) for x in page_records)==121
assert sum(len(x['allowed_ordered_visible_strings_static']) for x in page_records)==115
assert all(not x['render_authorized'] and not x['release_eligible'] for x in page_records+intent_records)
assert collections.Counter(x['branch_guard']['mode'] for x in page_records)==collections.Counter(x['branch']['mode'] for x in pages.values())
meta={'date':'2026-12-20','baseline_commit':'858d549e28f920b9fac7341c917f3485d4f9852e','status':'COMPILED_CANDIDATE_NOT_EXECUTABLE','compiler':'compile_w15_2_weather_candidates.py','source_pins':sources,'source_precedence':'Immutable source per-treatment provenance; presentation reset replaces visible title/copy furniture and design; weather overlay controls only day/time/atmosphere; new type measurements replace stale zones; latest approved scoped gear ledger overrides appearance approval only, no conditioning authority. All world/fact/branch/render holds remain.','treatments':38,'reader_slots':32,'active_generation_queue':[],'actual_results':None,'release_eligible':False}
args.out.mkdir(parents=True,exist_ok=True)
def write(name,data):
    path=args.out/name
    # compact per-record lines retain source traceability while staying below connector limits
    path.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
    return path
page_path=write('W15_2_RECOMPILED_WEATHER_PAGE_CONTRACTS_2026-12-20.proposal.json',dict(meta,schema='schemin.week15.round_one.candidate.page_contracts.v2',records=page_records))
intent_path=write('W15_2_RECOMPILED_WEATHER_GENERATION_INTENTS_2026-12-20.proposal.json',dict(meta,schema='schemin.week15.round_one.candidate.generation_intents.v2',records=intent_records))
print(json.dumps({'page_path':str(page_path),'intent_path':str(intent_path),'page_bytes':page_path.stat().st_size,'intent_bytes':intent_path.stat().st_size,'treatments':len(page_records),'reader_slots':32,'visible_strings':115,'storyboard_beats':121,'branch_counts':collections.Counter(x['branch_guard']['mode'] for x in page_records),'render_authorized':False}))
