#!/usr/bin/env python3
"""Additive, deterministic Phase06 candidate compiler; no render/authority mutator.

Read exact prior contract, intent, editorial amendment and scoped-access dossier.
The contract-only stage can be committed first; the intent then binds that exact
contract blob and commit. All previously certified-data and mount fields remain held.
"""
import argparse, copy, hashlib, json, math, re
from pathlib import Path
from PIL import ImageFont

P = 'planning/postseason/quarterfinals/'
CONTRACT = P + 'W15_2_PHASE_06_CONTINUATION_COMPILED_PAGE_CONTRACTS.proposal.json'
INTENT = P + 'W15_2_PHASE_06_CONTINUATION_COMPILED_GENERATION_INTENT_PACKETS.proposal.json'
AMENDMENT = P + 'W15_2_PHASE_06_CONTINUATION_COMBAT_BEACH_RESULTS_2026-12-18.proposal.json'
DOSSIER = P + 'W15_2_PHASE_06_SCOPED_AUTHORITY_DOSSIER_2026-12-18.proposal.json'
APPEARANCE = P + 'W15_2_SCOPED_SALTWIND_APPEARANCE_AUTHORITY_2026-12-18.json'
BROADCAST = P + 'W15_2_SCOPED_BROADCAST_EXCEPTION_FUTURE_REVIEW_2026-12-18.md'
QA = P + 'W15_2_PHASE_06_CONTINUATION_COMPILE_QA_2026-12-18.json'
WARDROBE = 'planning/postseason/LOSERS_BEACH_WARDROBE_2026.json'
BASE_CONTRACT = P + 'W15_2_PHASE_06_RECOMPILED_MEMO_PAGE_CONTRACTS.proposal.json'
BASE_INTENT = P + 'W15_2_PHASE_06_RECOMPILED_GENERATION_INTENT_PACKETS.proposal.json'
BASE_HEAD = '8fa9fce7b4181dd31c09ae9cdc5484d8716931d9'

def blob_bytes(b):
    return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()

def blob(path): return blob_bytes(Path(path).read_bytes())
def load(path): return json.loads(Path(path).read_bytes())
def dump(obj,path): Path(path).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def typography(t, reserve, body, headline):
    def wrap(text,font):
        lines=[]
        for w in text.split():
            if not lines or font.getlength(lines[-1]+' '+w)>936: lines.append(w)
            else: lines[-1]+=' '+w
        return lines
    h=wrap(t['source_title'],headline); b=[wrap(x,body) for x in t['source_exact_ordered_copy']]
    n=sum(map(len,b)); mb=round(max((body.getlength(l) for g in b for l in g),default=0),2)
    mh=round(max((headline.getlength(l) for l in h),default=0),2)
    height=142+94*len(h)+59*n+10*len(b)+reserve
    return dict(headline_wrapped=h,body_wrapped=b,body_lines=n,max_body_line_width_px=mb,
                headline_line_width_max_px=mh,text_height_plus_reserved_px=height,
                new_copy_footprint_percent=5*math.ceil((height+76)/1920*20),
                dynamic_field_layout_reserve_px=reserve,fits_width=mb<=936 and mh<=936,
                estimated_390px_main_text_px=round(48*390/1080,2),
                text_fit_pass=mb<=936 and mh<=936 and height<=1920)

def guard(tid,fixture):
    codes=['HOLD_ATLAS_PROMOTION_ROLE_ACCESS_AND_WORLD_TECH_ACTUAL_AUTHORIZATION']
    notes=[]
    if fixture=='86':
        codes+=['HOLD_INSPECTED_DRY_QUARRY_FOOTING_LOAD_AND_RECOVERY']
        notes+=['Use only after later dry-site inspection passes; matched rests and separate routes, recent rain/footing/drain/protected-slope review; rockfall or drain failure holds. Scenic removable faux chips only, not founding cut or service-only impact wall; no contestant sabotage. Portable practice-line vignette is reversible candidate-only, no actual green authority; P012 optional memory inset specifically omitted until separately approved.']
    if fixture=='87':
        codes+=['HOLD_EQUIVALENT_BODY_COMPATIBLE_LEVEL_INGRESS','HOLD_WIND_RAIN_BARRIER_STAFF_BODY_FIT','PITTS_SUPPLEMENTAL_APPEARANCE_APPROVED_INDEPENDENT_C1_AND_RENDERER_PATH_HELD','WILSON_NONACTIVE_AND_STALE_PRIMARY_CONFLICT_NEEDS_COMMISSIONER_SUPERSESSION']
        notes+=['Where present in the bound feature list, ready-room and level Lee Court remain separate editorial shots: existing gate links run through STAIR_LANES, not validated body-compatible level ingress. No additional unreferenced location panels. Do not depict a continuous entrance, stairs/cliff traversal or invented path. Protected finish terrace backdrop only. Matched neutral staffs, wind marker fabric; wind/rain/barrier/rig/body-fit review held. Pitts three heads plus one torso, two arms/two humanoid legs, no coil; Wilson integrated gorilla centaur four hooves. Commissioner approved exact corrected Look Book supplementary appearance guidance only, not primary replacement or renderer conditioning; independent C1 remains held.']
    if fixture=='88':
        codes+=['HOLD_CONTROLLED_TIDAL_WINDOW_CONTAINED_ROUTE_RESCUE']
        notes+=['Dry court/quay symbolism only; separate contained marker routes require controlled tidal window, matched body-fit, footing, baffle and rescue review. Surge/unsafe tide holds whole trial; no dry substitute/open sea or gate/seawall actuation. Static gilded door, castle and target props, no working plumbing, slide, projectile, actual restraint or injury.']
    if tid in {'P004','P012-W11','P012-W12','P013','P020-W5','P020-W6','P021-W5','P021-W6','P022','P030-W2','P030-W3'}:
        codes+=['HOLD_SUPERVISED_CONTESTANT_TO_PUBLIC_RESULT_TRANSITION']
        notes+=['Public result court/loggia and protected contestant shot are discrete editorial panels, not a connected route or approved admission. Supervised transition proof remains held.']
    if tid in {'P003','P026','P030-W2','P030-W3'}:
        codes+=['HOLD_BYE_SUITE_ROLE_ADMISSION_AND_NO_DIRECT_LIVE_SIGHTLINE']
        notes+=['Detached conceptual suite inset/public report only; no literal screen, direct arena sightline, admission or command authority. Cloak silhouette, championship belt and gold eyes, no wearable crown. Six wooden pawns, miniature open pillory only, no actual punishment.']
    if tid in {'P031','P032'}:
        codes+=['HOLD_PUBLIC_RESORT_ADMISSION_INFRASTRUCTURE_AND_ELECTRONIC_FEEDS']
        notes+=['Pool and beach-level bar are visual opening-reader precedent only, not approved hydraulic/minibar infrastructure. Public paper report or three detached non-diegetic editorial windows using abstract wall/book/door motifs only; no identifiable additional duelists in windows, actual powered TVs, live feed, score or odds. Cabana guest row background only. LLC visibly buoyant, mouth and nose above water.']
    if tid=='P032':
        codes+=['HOLD_ESCORTED_ROUTE_042_AND_THREE_CERTIFIED_UNIQUE_ELIMINATIONS','PITTS_OR_WILSON_IF_SELECTED_SUPPLEMENTAL_APPROVED_C1_AND_RENDERER_PATH_PENDING']
        notes+=['No route activation; exactly three distinct playoff losers, escorted candidate edge 042/reception only after all finals. Five fixed residents plus selected three; no HMB, no speculative participants, no all-six mounts. Eight owner identities only, all required selected-reference assets including approved Jordan appearance alongside historical primary if selected. No Pitts coil or Jordan dart patch.']
    return codes,' '.join(notes)

def visual(am):
    # Resolve source contradictions without major creative changes.
    v=am['visual_choreography']
    v=v.replace('crown-like silhouetted cloak','distinctive dark silhouetted cloak (no wearable crown)')
    v=v.replace('use level Lee Court and accessible gates, not stairs','use distinct ready-room and official wind-marker flag editorial panels; level Lee Court contest begins next folio; entrance route unverified, no stairs depicted')
    v=v.replace('Three editorial TV-shaped windows: quarry green-reading/wall, Saltwind book vs three heads, Breakwater gilded door','Three detached non-diegetic editorial windows: abstract quarry green/wall, Saltwind book/three emerald marks, Breakwater gilded door (no additional recognizable duelists)')
    return v

def reconcile_selected_ref_wording(s):
    return s.replace('only selected three plus five base owner references mounted','only eight owner identities (five base plus three selected); all required selected-reference assets mounted, including approved Jordan appearance alongside historical primary if selected').replace('mount only those 8 owner refs','mount all required selected-reference assets for only those eight owner identities, including approved Jordan appearance alongside historical primary if selected')

def compile_contract(bc,bi,o,d,args):
    result=copy.deepcopy(bc); oms={a['treatment_id']:a for a in o['amendments']}; rows={r['treatment_id']:r for r in d['per_treatment']}
    assert len(oms)==36 and set(o['unchanged_treatments'])=={'P001','P002'}
    assert len(result['folios'])==len(rows)==38
    assert bc['truth_gate']==bi['truth_gate'] and bc['truth_gate']['certified_results'] is None
    result['source_commit']=args.source_commit
    result['status']='CONTINUATION_COMPILED_CANDIDATE_HOLD_NO_RENDER'
    result['previous_source_commit']=BASE_HEAD
    # Historic source remains preserved in the baseline; new candidate links exact corrected wardrobe.
    for r in result['authoritative_source_refs']:
        if r['path']==WARDROBE: r['blob_sha']=args.wardrobe_blob
    pitts=result['character_reference_registry']['6']
    pitts['historical_beach_wardrobe_status']=pitts['beach_wardrobe_status']
    pitts['beach_wardrobe_status']='ANATOMY_TEXT_CORRECTED_NO_COIL_SUPPLEMENTAL_APPEARANCE_APPROVED_INDEPENDENT_C1_PENDING'
    pitts['beach_wardrobe_corrected_blob']=args.wardrobe_blob
    for key in ['5','6']:
        entry=result['character_reference_registry'][key]
        entry['supplementary_visual_evidence']['historical_authority']=entry['supplementary_visual_evidence']['authority']
        entry['supplementary_visual_evidence']['authority']='COMMISSIONER_AUTHORIZED_SUPPLEMENTARY_APPEARANCE_GUIDANCE_ONLY; NO PRIMARY REPLACEMENT OR RENDERER MOUNT; INDEPENDENT C1 PENDING; NO ODDS/TEXT AUTHORITY'
        entry['supplementary_visual_evidence']['approval_receipt']={'path':APPEARANCE,'blob_sha':args.appearance_blob,'scope':'supplemental only','actual_mount':None}
    for path,sha in [(BASE_CONTRACT,blob(args.base_contract)),(BASE_INTENT,blob(args.base_intent)),(AMENDMENT,blob(args.overlay)),(DOSSIER,blob(args.dossier)),(APPEARANCE,args.appearance_blob),(BROADCAST,args.broadcast_blob)]:
        result['authoritative_source_refs'].append({'path':path,'blob_sha':sha})
    result['continuation_preflight']={'baseline_commit':BASE_HEAD,'baseline_contract_blob':blob(args.base_contract),'baseline_intent_blob':blob(args.base_intent),'editorial_amendment_blob':blob(args.overlay),'authority_dossier_blob':blob(args.dossier),'wardrobe_corrected_blob':args.wardrobe_blob,'active_authority':False,'render_eligible':False,'updated_treatments':36,'unchanged_treatments':['P001','P002'],'exact_copy_replacements':['P031','P032'],'owner_feedback_open':['Phillip Pitts','Wilson Look'],'odds_status':o['odds']['status'],'scope':'Prior Phase06 audit is historical baseline only; new QA receipt is separate.'}
    result['continuation_preflight']['founder_decisions']={'supplemental_appearance_approved':{'path':APPEARANCE,'blob_sha':args.appearance_blob},'broadcast_future_review_only':{'path':BROADCAST,'blob_sha':args.broadcast_blob},'actual_world_tech_ratified':False,'actual_c1_or_mount':False}
    for c in result['folios']:
        tid=c['treatment_id']; a=oms.get(tid)
        assert c['encounter']['active_location_id'] is None and c['actual_artifact'] is None and not c['ready_for_render']
        if not a: continue
        assert a['fixture_id']==c['fixture_id'] and a['base_branch']==c['branch'] and a['base_exact_copy']==c['proposed_exact_copy']
        codes,notes=guard(tid,c['fixture_id']);v=visual(a)
        old=c['camera_and_composition']['exact_editorial_brief']
        c['proposed_display_title']=a['proposed_title'];c['proposed_exact_copy']=a['proposed_exact_copy']
        c['copy_budget']['exact_proposed_words']=sum(len(x.split()) for x in a['proposed_exact_copy'])
        c['continuation_amendment']={'source':AMENDMENT,'source_blob':blob(args.overlay),'visual_choreography':v,'reciprocal_clash_rhythm':a['reciprocal_clash_rhythm'],'optional_dialogue_not_active_copy':a['optional_fictional_dialogue'],'guard_codes':codes,'guard_dossier':DOSSIER,'candidate_access_placement_count':len(rows[tid]['features']),'actual_authorization':False}
        if tid in {'P031','P032'}:
            c['prose_tells']=' '.join(a['proposed_exact_copy'])
            c['reader_takeaway']='Five fixed residents acknowledge verified schedule-only rivalries without scores or invented rooting.' if tid=='P031' else 'Exactly three certified eliminated contenders join the five fixed residents; no speculative results or semifinal predictions.'
            c['image_tells']='Safe buoyant LLC and five familiar resort residents; abstract editorial reactions to three unresolved contests.' if tid=='P031' else 'Same resort composition now welcoming exactly three certified distinct arrivals; all eight silhouettes readable.'
            c['art_text_ratio']='Art-led distributed copy; elevated composition risk, no shrink or obstruction; exact 390px raster QA pending.'
            c['mobile_risk']+=' Expanded dialogue: reserve quiet text pockets; no text over faces, anatomy or label reserve; independently verify native reader 390px.'
            c['foreground']='Five fixed residents with personal props; LLC safely afloat and fixed retriever distinct.' if tid=='P031' else 'Five fixed residents and exactly three future certified arrivals; no HMB or unselected characters.'
            c['background']='Candidate terrace/pool and beach-level bar visual precedent only; abstract detached page-design windows or paper report, no active facility/tech.'
            c['forbidden_mutations']=[s.replace('No tracked consolation matchup or speculative eliminated character.','No tracked consolation scores or results; schedule-only pairing recognition (no speculative eliminated character).') for s in c['forbidden_mutations']]
            # The dry-only wording is superseded by visual pool precedent (not actual infrastructure).
            old='' if tid=='P031' else reconcile_selected_ref_wording(old)
        else:
            c['image_tells']+=' '+(a['reciprocal_clash_rhythm'] or v)
        c['camera_and_composition']['exact_editorial_brief']=' '.join(x for x in [old,v,a['reciprocal_clash_rhythm'],notes] if x)
        c['midground']=c['camera_and_composition']['exact_editorial_brief']
        c['forbidden_mutations'].append(notes)
        if c['fixture_id']=='87':c['encounter']['route_required']+=' HOLD_EQUIVALENT_BODY_COMPATIBLE_LEVEL_INGRESS; no continuous route depicted; no stairs or fabricated path.'
        c['required_qa'].append('Scoped authority dossier: resolve actual role/site/source permissions and candidate guard codes; no approval inferred.')
    return result

def compile_intent(bc,bi,o,d,nc,args):
    out=copy.deepcopy(bi); oms={x['treatment_id']:x for x in o['amendments']}; crows={x['treatment_id']:x for x in nc['folios']}
    contract_pointer={'path':CONTRACT,'blob_sha':blob(args.contract_output),'source_commit':args.contract_commit}
    out['source_commit']=args.contract_commit;out['source_contract']={k:v for k,v in contract_pointer.items() if k!='source_commit'}
    out['status']='CONTINUATION_COMPILED_DRAFTS_HOLD_DO_NOT_SUBMIT'
    out['candidate_structural_validator']={'status':'COMPILED_CANDIDATE_NEW_QA_RECEIPT_REQUIRED','prior_phase06_audit':bi['candidate_structural_validator'],'scope':'Historical prior audit applies to base only; independent new receipt separately indexed. Zero actual generations or permissions.','render_true':0}
    out['continuation_preflight']={'source_amendment':AMENDMENT,'source_amendment_blob':blob(args.overlay),'authority_dossier':DOSSIER,'dossier_blob':blob(args.dossier),'qa_receipt':QA,'render_authorized':False,'actual_jobs':0,'changed_treatments':36,'unchanged_treatments':['P001','P002'],'exact_copy_replacements':['P031','P032'],'founder_decisions':nc['continuation_preflight']['founder_decisions']}
    body=ImageFont.truetype(args.body_font,48);head=ImageFont.truetype(args.head_font,76)
    for r in out['records']:
        tid=r['treatment_id']; c=crows[tid]; a=oms.get(tid)
        r['source_contract']={**contract_pointer,'treatment_id':tid}
        if not a:continue
        codes,notes=guard(tid,c['fixture_id']);v=visual(a); oldref=reconcile_selected_ref_wording(r['scene_specific_refinement']) if tid=='P032' else r['scene_specific_refinement']
        r['generation_intent_id']='W15.2-'+tid+'-DRAFT-V3';r['mount_receipt']['generation_intent_id']=r['generation_intent_id']
        r['composition']=c['camera_and_composition']['exact_editorial_brief']
        r['scene_specific_refinement']=' '.join(x for x in [oldref if tid!='P031' else '',v,a['reciprocal_clash_rhythm'],notes] if x)
        r['camera']['decisive_instant']=c['image_tells'];r['camera']['focal_hierarchy']=r['scene_specific_refinement']
        if tid=='P014':
            r['camera']['position']='Mirrored ready rooms and detached official wind-marker viewpoints; no continuous route, no Lee Court shot until P015.'
        if tid in {'P031','P032'}:
            r['camera']['position']='Wide integrated resort scene; five fixed residents only, arrivals confined to P032; no active technology.' if tid=='P031' else 'Wide integrated resort scene, exactly five fixed residents and three certified arrivals, eight distinct owner identities; no active technology.'
            r['camera']['shot_scale']='One establishing portrait with controlled quiet copy pockets and abstract editorial inserts'
        r['foreground']=c['foreground'];r['midground']=c['midground'];r['background']=c['background']
        t=r['text_policy'];t['source_title']=c['proposed_display_title'];t['source_exact_ordered_copy']=c['proposed_exact_copy'];t['allowed_ordered_visible_strings']=t['proposed_exact_furniture']+[t['source_title']]+t['source_exact_ordered_copy']
        q=t['copy_zone_plan'];q.update(typography(t,q['dynamic_field_layout_reserve_px'],body,head));assert q['text_fit_pass']
        if tid in {'P031','P032'}:
            q['measurement_ref']=QA;q['composition_risk']='HIGH_DISTRIBUTED_COPY_FOOTPRINT_ACTUAL_RASTER_MOBILE_QA_PENDING'
        r['blockers']=list(dict.fromkeys(r['blockers']+codes))
        if c['fixture_id']=='87':
            # Keep exact expected IDs, hashes, source and null mount; update only the obsolete hold label.
            r['blockers']=[x for x in r['blockers'] if x!='PITTS_LOWER_BODY_REFERENCE_PROOF_PENDING']
            for ref in r['reference_requirements']:
                if ref['character_id']=='CHAR-PHILLIP-PITTS':
                    assert ref['semantic_status']=='HOLD_FULL_BODY_REFERENCE_PROOF_AND_BEACH_COIL_SUPERSESSION'
                    ref['semantic_status']='SUPPLEMENTAL_APPEARANCE_APPROVED_HOLD_INDEPENDENT_C1_AND_RENDERER_PATH; BEACH_ANATOMY_TEXT_CORRECTED_NO_COIL'
        r['continuation_amendment']=c['continuation_amendment']
        sp=r['scene_direction_projection'];sp['narrative_objective']=c['reader_takeaway'];sp['character_intentions']=[{**x,'intention':c['image_tells']} for x in sp['character_intentions']]
        sp['blocking']['positions']=r['composition'];sp['blocking']['action_axis']=r['camera']['position'];sp['camera']=copy.deepcopy(r['camera'])
        sp['environment'].update(foreground=r['foreground'],midground=r['midground'],background=r['background']);sp['continuity']['forbidden_mutations']=c['forbidden_mutations']
        sp['story_first'].update(causal_action=c['image_tells'],visible_consequence=c['reader_takeaway'],independent_editorial_verdict='PENDING_CONTINUATION_QA_AND_ACTUAL_GATES')
        dna=r['creative_dna_projection'];dna['image_tells']=c['image_tells'];dna['prose_tells']=c['prose_tells'];dna['creative_dna']['cinematic_sequence']['sequence_beats']=[c['continuity_in'],c['image_tells'],c['continuity_out']];dna['creative_dna']['cinematic_sequence']['narrative_text']='\n'.join(t['source_exact_ordered_copy'])
        # Rebuild the exact visible text boundary; every prior branch and reference remains frozen.
        locks='; '.join(x['character_id']+': '+x['lock'] for x in c['temporal_canon_receipts'])
        r['draft_prompt']=f"FUTURE CANDIDATE ONLY — DO NOT EXECUTE until all actual authorization, location, source, fact, mount and branch gates pass. One original integrated editorial PNG, native 1080×1920 (9:16). {t['source_title']} — {r['story_beat']}. Purpose: {c['reader_takeaway']}. Composition: {r['composition']} Camera: {r['camera']['position']}; {r['camera']['shot_scale']}. Light: {r['lighting']}. Foreground: {r['foreground']} Background: {r['background']} Prior refinement: {oldref if tid!='P031' else 'Revised resort visual precedent only.'} Character locks: {locks}. Candidate features only: {', '.join(r['candidate_feature_handles'])}; no active LOC. Exact integrated typography: 72px margin, 76px headline, 48px main, distributed footprint estimate {q['new_copy_footprint_percent']}%; no shrink, copy over bodies, invented names or scores. Only text between boundaries is authorized for this draft; final certified data fields are separate and held.\nSOURCE TEXT BEGINS\n"+'\n'.join(t['allowed_ordered_visible_strings'])+'\nSOURCE TEXT ENDS.\n'+ ' '.join(c['forbidden_mutations'])+' No textless plate, crop/resize, scoreboard fabrication or owner-quote attribution. Actual native raster, mobile, exact reference and publication QA separate.'
        assert r['run_id'] is None and not r['render_authorized'] and r['world_location_id'] is None and r['actual_current_result'] is None
    out['creative_dna_issue_projection']['pages']=[copy.deepcopy(r['creative_dna_projection']) for r in out['records']]
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('base-contract','base-intent','overlay','dossier','source-commit','wardrobe-blob','appearance-blob','broadcast-blob','contract-output'):
        p.add_argument('--'+k,required=True)
    p.add_argument('--contract-commit');p.add_argument('--intent-output');p.add_argument('--body-font',default='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf');p.add_argument('--head-font',default='/usr/share/fonts/truetype/artifacts/playfair-display/PlayfairDisplay_700Bold.ttf')
    args=p.parse_args();bc,bi,o,d=map(load,(args.base_contract,args.base_intent,args.overlay,args.dossier))
    assert (blob(args.base_contract),blob(args.base_intent),blob(args.overlay))==('37a3939b28582da4ba47109e8fd33f9e53ebeb88','52a19a5e142b5a77d4b36be77c9288b1fbbe4862','55cad08a6c5beb2c4369e2fa51d82f1da957b127')
    nc=compile_contract(bc,bi,o,d,args);dump(nc,args.contract_output)
    if args.intent_output:
        assert args.contract_commit and re.fullmatch(r'[0-9a-f]{40}',args.contract_commit)
        ni=compile_intent(bc,bi,o,d,nc,args);dump(ni,args.intent_output)
    print(json.dumps({'contract_blob':blob(args.contract_output),'intent_blob':blob(args.intent_output) if args.intent_output else None,'treatments':len(nc['folios']),'ready_for_render':0}))

if __name__=='__main__': main()
