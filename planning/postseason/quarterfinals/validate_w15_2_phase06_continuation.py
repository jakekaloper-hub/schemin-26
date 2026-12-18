import sys, os, json, hashlib, importlib.util, math, re, collections
from pathlib import Path
from PIL import ImageFont

# Read-only independent candidate-preproduction audit.
# args: original_contract original_intent continuation_overlay new_contract new_intent
root=Path(os.environ.get('SCHEMIN_QA_ROOT', str(Path(__file__).resolve().parents[3])))
sys.path.insert(0,str(root/'memo-os'))
from scene_direction import preflight
spec=importlib.util.spec_from_file_location('validate_creative_dna', root/'memo-os/creative-dna/validate_creative_dna.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
registry=json.loads((root/'memo-os/creative-dna/COMMISSIONER_CREATIVE_DNA_V1.json').read_text())
body=ImageFont.truetype(os.environ.get('SCHEMIN_BODY_FONT','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),48)
head=ImageFont.truetype(os.environ.get('SCHEMIN_HEAD_FONT','/usr/share/fonts/truetype/artifacts/playfair-display/PlayfairDisplay_700Bold.ttf'),76)

def wrap(text,font):
    lines=[]
    for w in text.split():
        if not lines or font.getlength(lines[-1]+' '+w)>936: lines.append(w)
        else:lines[-1]+=' '+w
    return lines
def measurements(t, reserve):
    H=wrap(t['source_title'],head);B=[wrap(x,body) for x in t['source_exact_ordered_copy']]
    n=sum(map(len,B));mb=round(max((body.getlength(l) for g in B for l in g),default=0),2);mt=round(max((head.getlength(l) for l in H),default=0),2)
    ht=142+94*len(H)+59*n+10*len(B)+reserve
    return dict(headline_wrapped=H,body_wrapped=B,body_lines=n,max_body_line_width_px=mb,headline_line_width_max_px=mt,text_height_plus_reserved_px=ht,new_copy_footprint_percent=5*math.ceil((ht+76)/1920*20),dynamic_field_layout_reserve_px=reserve,fits_width=mb<=936 and mt<=936,estimated_390px_main_text_px=round(48*390/1080,2),text_fit_pass=mb<=936 and mt<=936 and ht<=1920)
def git_sha(p):
    b=Path(p).read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def load(p):return json.loads(Path(p).read_bytes())
bc,bi,o,nc,ni=[load(p) for p in sys.argv[1:6]]
bcs={r['treatment_id']:r for r in bc['folios']}; bis={r['treatment_id']:r for r in bi['records']}; ncs={r['treatment_id']:r for r in nc['folios']}; nis={r['treatment_id']:r for r in ni['records']}; oms={r['treatment_id']:r for r in o['amendments']}
checks=[]; errs=[]; warnings=[]
def check(c,k):
    checks.append(k)
    if not c:errs.append(k)
check(len(bcs)==len(bis)==len(ncs)==len(nis)==38,'exact unique treatment cardinality')
check(set(bcs)==set(bis)==set(ncs)==set(nis)==set(oms)|set(o['unchanged_treatments']),'exact coverage')
check(len(oms)==36 and set(o['unchanged_treatments'])=={'P001','P002'},'overlay coverage')
check(nc['truth_gate']==bc['truth_gate']==ni['truth_gate']==bi['truth_gate'],'exact outcome alternatives preserved')
check(nc['truth_gate']['certified_results'] is None,'no certified results')
check(ni['active_generation_queue']==[],'no active queue')
check(nc['native_geometry']==bc['native_geometry'],'geometry held')
check(len(nc['folios'])==len(ni['records'])==38,'no duplicate rows')
check(len({r['reader_slot'] for r in nc['folios']})==32,'32 reader slots')
check(ni['source_contract']['blob_sha']==git_sha(sys.argv[4]),'top-level exact contract blob pointer')
modes=collections.Counter(r['branch']['mode'] for r in nc['folios'])
check(sorted(modes.values())==[1,12,25],'round/shared/conditional counts')
scene=[];type_metrics={}
for tid,c in ncs.items():
    r=nis[tid];old=bcs[tid];oldi=bis[tid];am=oms.get(tid)
    base_identity=['treatment_id','page_id','reader_slot','fixture_id','branch','owners_present','characters_present','optional_dynamic_cast','temporal_canon_receipts','reference_assets','deterministic_data_fields','fact_lock_receipts','output_format','output_width_px','output_height_px','output_aspect_ratio']
    for k in base_identity:check(c[k]==old[k],f'{tid} preserves contract {k}')
    for k in ['treatment_id','issue_id','page_id','candidate_location_id','candidate_feature_handles','character_packet_ids','reference_asset_ids','reference_asset_hashes','dynamic_cast_selector','expected_dimensions','branch_guard']:
        check(r[k]==oldi[k],f'{tid} preserves intent {k}')
    expected_refs=json.loads(json.dumps(oldi['reference_requirements']))
    ref_delta_count=0
    for ref in expected_refs:
        if ref.get('character_id')=='CHAR-PHILLIP-PITTS':
            check(ref['semantic_status']=='HOLD_FULL_BODY_REFERENCE_PROOF_AND_BEACH_COIL_SUPERSESSION',f'{tid} prior Pitts hold exact')
            ref['semantic_status']='SUPPLEMENTAL_APPEARANCE_APPROVED_HOLD_INDEPENDENT_C1_AND_RENDERER_PATH; BEACH_ANATOMY_TEXT_CORRECTED_NO_COIL'
            ref_delta_count+=1
    check(r['reference_requirements']==expected_refs,f'{tid} exactly preserves reference_requirements except scoped Pitts hold label')
    if tid in ('P013','P014','P015','P016','P017','P018','P019','P020-W5','P020-W6','P021-W5','P021-W6'):check(ref_delta_count==1,f'{tid} exactly one targeted Pitts label')
    else:check(ref_delta_count==0,f'{tid} no Pitts reference label change')
    for key in ['venue_id','source_feature_handles','secondary_candidate_feature_handles','active_location_id']:
        check(c['encounter'].get(key)==old['encounter'].get(key),f'{tid} preserves encounter {key}')
    # optional additions to safety text do not replace existing safety guards.
    exp_title=am['proposed_title'] if am else old['proposed_display_title'];exp_copy=am['proposed_exact_copy'] if am else old['proposed_exact_copy']
    check(c['proposed_display_title']==exp_title,f'{tid} exact title')
    check(c['proposed_exact_copy']==exp_copy,f'{tid} exact copy')
    if tid in ('P031','P032'):
        check(c['copy_budget']['exact_proposed_words']==sum(len(x.split()) for x in exp_copy),f'{tid} exact word count')
    if am:
        check(c['image_tells']!=old['image_tells'] or c['camera_and_composition']['exact_editorial_brief']!=old['camera_and_composition']['exact_editorial_brief'],f'{tid} visual choreography updated')
    else:
        for k in ['image_tells','prose_tells','camera_and_composition','proposed_display_title','proposed_exact_copy']:
            check(c[k]==old[k],f'{tid} unchanged {k}')
    t=r['text_policy']; expected_visible=t['proposed_exact_furniture']+[exp_title]+exp_copy
    check(t['source_title']==exp_title,f'{tid} source title')
    check(t['source_exact_ordered_copy']==exp_copy,f'{tid} source ordered copy')
    check(t['allowed_ordered_visible_strings']==expected_visible,f'{tid} visible strings')
    m=re.search(r'SOURCE TEXT BEGINS\n(.*?)\nSOURCE TEXT ENDS',r['draft_prompt'],re.S)
    check(bool(m) and m.group(1).splitlines()==expected_visible,f'{tid} prompt exact text boundary')
    check(t['actual_data_lock'] is None,f'{tid} no data lock')
    check(t['deterministic_data_fields']==oldi['text_policy']['deterministic_data_fields'],f'{tid} data-reserve fields unchanged')
    check(t['unresolved_dynamic_fields']==oldi['text_policy']['unresolved_dynamic_fields'],f'{tid} dynamic fields remain')
    check(r['source_contract']['blob_sha']==git_sha(sys.argv[4]),f'{tid} exact new contract blob')
    q=t['copy_zone_plan'];mv=measurements(t,oldi['text_policy']['copy_zone_plan']['dynamic_field_layout_reserve_px']);type_metrics[tid]=mv
    for k,v in mv.items():check(q.get(k)==v,f'{tid} exact typography {k}')
    check(not c['ready_for_render'] and c['actual_artifact'] is None,f'{tid} contract hold')
    check(r['world_location_id'] is None and r['actual_current_result'] is None and r['run_id'] is None,f'{tid} no active location/result/job')
    check(not r['render_authorized'] and not r['render_submitted'] and not r['release_eligible'],f'{tid} intent hold')
    check(r['artifact_receipt']['asset_id'] is None and r['artifact_receipt']['content_hash'] is None,f'{tid} no artifact')
    check(r['mount_receipt']['mounted_reference_ids']==[] and r['mount_receipt']['mounted_reference_hashes']==[] and r['mount_receipt']['verified_at'] is None,f'{tid} no mount claim')
    check(r['mount_receipt']['expected_reference_ids']==oldi['mount_receipt']['expected_reference_ids'] and r['mount_receipt']['expected_reference_hashes']==oldi['mount_receipt']['expected_reference_hashes'],f'{tid} expected mount vectors held')
    check(r['mount_receipt']['generation_intent_id']==r['generation_intent_id'],f'{tid} mount receipt identity')
    assert r['scene_direction_projection']['reference_receipts']==[],tid
    scene.append((tid,preflight(r['scene_direction_projection'])))
    d=r['creative_dna_projection'];pages=ni['creative_dna_issue_projection']['pages']; p=[x for x in pages if x['page_id']==tid]
    # issue projection page_id convention is per treatment, not reader folio; inspect the record's declared ID.
    if not p:p=[x for x in pages if x['page_id']==d['page_id']]
    check(d in p,f'{tid} creative issue projection exact aligned')
    for patt, obj in d.get('creative_dna',{}).items():
        if patt=='cinematic_sequence':check(obj['narrative_text']=='\n'.join(exp_copy),f'{tid} exact creative narrative text')
    if tid in ['P031','P032'] and mv['new_copy_footprint_percent']>50:warnings.append(f"{tid} text estimated distributed footprint {mv['new_copy_footprint_percent']}%: final visual/mobile high risk")
status=collections.Counter(x[1]['status'] for x in scene)
check(status.get('BLOCK',0)==0 and status.get('PREVIS_READY',0)==2 and status.get('HOLD',0)==36,'2 PREVIS_READY /36 HOLD and zero structural block')
check(sum(x[1]['can_render'] for x in scene)==0,'no scene can_render')
deficiencies=mod.validate_packet(ni['creative_dna_issue_projection'],registry)
check(not deficiencies,'creative DNA candidate validator zero deficiencies')
print(json.dumps({'passed':len(checks)-len(errs),'checks':len(checks),'violations':errs,'warnings':warnings,'scene_statuses':status,'creative_deficiencies':deficiencies,'type_metrics':{k:type_metrics[k] for k in ['P031','P032']},'contract_git_blob':git_sha(sys.argv[4]),'intent_git_blob':git_sha(sys.argv[5]),'scope':'Read-only proposed candidate structurally evaluated; no actual raster, mount, result, or release authority.'},ensure_ascii=False,indent=2))
sys.exit(bool(errs))

