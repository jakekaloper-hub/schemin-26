"""Read-only continuity audit of the Sunday storyboard sidecars. No rendering or release."""
from pathlib import Path
import hashlib, json, sys
here=Path(__file__).resolve().parent
source=Path(sys.argv[1]) if len(sys.argv)>1 else here
read=lambda p:json.loads(p.read_text())
pins={'W15_2_PHASE_06_CONTINUATION_COMPILED_PAGE_CONTRACTS.proposal.json':'ad77a8f83e1ac73f76c7082240e9810c2dd9a084','W15_2_MEMO_W15_209_EDITORIAL_ROLE_STAGING_OVERLAY_2026-12-18.proposal.json':'31d0491de5c7f25294596ebeb994e36d0e3e3a2c'}
def check(x,msg):
    if not x: raise AssertionError(msg)
for f,s in pins.items():
    b=(source/f).read_bytes()
    check(hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==s,'pinned source '+f)
base=read(source/list(pins)[0]); role=read(source/list(pins)[1])
a=read(here/'W15_2_IRON_QUARRY_SALTWIND_CINEMATIC_STORYBOARD_CONTINUITY_2026-12-20.proposal.json')
b=read(here/'W15_2_BREAKWATER_BEACH_HMB_CINEMATIC_STORYBOARD_2026-12-20.proposal.json')
by={r['treatment_id']:r for r in base['folios']}
by_role={r['treatment_id']:r for r in role['treatments']}
rows=a['storyboards']+b['treatments']
check(len(rows)==38 and len(by)==38 and {r['treatment_id'] for r in rows}==set(by),'38 nonduplicated treatments')
check({r['treatment_id'].split('-')[0] for r in rows}=={f'P{i:03}' for i in range(1,33)},'32 reader slots')
norm=lambda xs:[x['handle'] if isinstance(x,dict) else x for x in xs]
for r in a['storyboards']:
    k=r['treatment_id'];f=by[k];q=by_role[k]
    for name,x,y in [('title',r['locked_title'],f['proposed_display_title']),('copy',r['locked_exact_copy'],f['proposed_exact_copy']),('branch',r['locked_branch'],f['branch']),('feature role',r['source_feature_handles'],q['source_feature_handles']),('guarded addition handles',norm(r['guarded_additive_editorial_references']),norm(q['guarded_additive_editorial_references']))]:check(x==y,k+' '+name)
    check(r['actual_results'] is None and not r['actual_access'] and not r['render_authorized'] and not r['release_eligible'],k+' unchanged held scope')
    check(bool(r['shot_flow'] and r['story_state_in'] and r['story_state_out'] and r['rhythmic_bridge']),k+' continuity')
for r in b['treatments']:
    k=r['treatment_id'];f=by[k];q=by_role[k]
    for name,x,y in [('title',r['source_title'],f['proposed_display_title']),('copy',r['exact_locked_copy'],f['proposed_exact_copy']),('branch',r['source_branch_guard'],f['branch']),('contract feature',r['locked_contract_feature_handles'],f['encounter']['source_feature_handles']),('feature role',r['role_overlay_source_feature_handles'],q['source_feature_handles']),('guarded addition handles',norm(r['role_overlay_guarded_additive_editorial_references']),norm(q['guarded_additive_editorial_references']))]:check(x==y,k+' '+name)
    check(r['actual_result'] is None and not r['actual_access'] and not r['render_authorized'] and not r['release_eligible'],k+' unchanged held scope')
    check(bool(r['previsualization_beats'] and r['entry_state'] and r['exit_bridge']),k+' continuity')
check(sum(len(r['shot_flow']) for r in a['storyboards'])+sum(len(r['previsualization_beats']) for r in b['treatments'])==121,'121 scoped beats')
check(sum(r['branch']['mode']=='CONDITIONAL_VICTORY' for r in by.values())==12,'six victory/aftermath branch pairs')
check(a['truth_gate']['actual_results'] is None and a['truth_gate']['P032_selection'] is None and b['round_guard']['actual_outcome'] is None and b['round_guard']['P032_selection'] is None,'no outcome or arrival selection')
check(not a['render_authorized'] and not b['hold']['actual_renderer_authorized'],'no generation authorization')
print('PASS: 38 treatments, 32 slots, 121 beats; exact title/copy, branch/role handle continuity, entry/exit beats, 12 conditional treatments, null P032, no render or release.')
