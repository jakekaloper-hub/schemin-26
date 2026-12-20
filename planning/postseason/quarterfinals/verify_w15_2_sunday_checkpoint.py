"""Read-only Sunday snapshot/overlay audit, no promotion or generation.
Usage: python verify_w15_2_sunday_checkpoint.py [baseline quarterfinals dir]
When installed beside the pinned source files, no argument is needed.
"""
import hashlib
import itertools
import json
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
baseline = Path(sys.argv[1]) if len(sys.argv) > 1 else here
files = {
    'W15_2_PHASE_06_CONTINUATION_COMPILED_PAGE_CONTRACTS.proposal.json': 'ad77a8f83e1ac73f76c7082240e9810c2dd9a084',
    'W15_2_PHASE_06_CONTINUATION_COMPILED_GENERATION_INTENT_PACKETS.proposal.json': '176e306debe6f598df7e779fb6124bb0084ca5ab',
    'W15_2_PHASE_03_INKLINGS_COMBAT_MANUSCRIPT_2026-12-18.md': '0401513d1e013f4ed10a43b3f313cde44bc12ace',
    'W15_2_PHASE_06_CONTINUATION_BOARD_2026-12-18.md': '2e02125f045a457d47b10c78ca9e3d058eecfcf4',
    'W15_2_208_source_selection_reconciliation.proposal.json': 'dca75d1bc6a92d62bcff4a1e8714a2ade798787b',
    'W15_2_MEMO_W15_209_EDITORIAL_ROLE_STAGING_OVERLAY_2026-12-18.proposal.json': '31d0491de5c7f25294596ebeb994e36d0e3e3a2c',
    'W15_2_MEMO_W15_208_209_SCOPED_CLOSURE_2026-12-18.md': '2705f0194b71d29854080723bfc33efead1c76f0',
}
checks = []
def check(label, cond):
    if not cond:
        raise AssertionError(label)
    checks.append(label)
def read(path):
    return json.loads(path.read_text())
for name, sha in files.items():
    b = (baseline / name).read_bytes()
    check('pinned source '+name, hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==sha)
s=read(here/'W15_2_SUNDAY_SPORTS_INTELLIGENCE_2026-12-20.json')
p=read(here/'W15_2_SUNDAY_PRODUCTION_ADVISORY_REVIEW_2026-12-20.proposal.json')
c=read(baseline/next(iter(files)))
i=read(baseline/list(files)[1])
check('league', s['league']['league_id']=='1417621' and s['league']['season']==2026 and s['league']['matchup_period']==15)
check('teams', set(t['team_id'] for t in s['teams'])==set(range(1,13)) and len(s['teams'])==12)
check('7 matchup rows', len(s['matchups'])==7)
check('fixture roster exactly once', sorted(x for m in s['matchups'] for x in [m['home'],m['away']] if x is not None)==list(range(1,13)))
check('winner undecided', all(m['provider_winner']=='UNDECIDED' for m in s['matchups']))
check('bye assignments', {m['home'] for m in s['matchups'] if m['bye']}=={1,8})
check('quarterfinal pairs', {frozenset([m['home'],m['away']]) for m in s['matchups'] if not m['bye'] and m['bracket']=='WINNERS_BRACKET'}=={frozenset(x) for x in [(11,12),(5,6),(2,3)]})
check('history',len(s['history']['matchups'])==84 and s['history']['retrieved_regular_season_scoreboards']==list(range(1,15)))
check('NFL schedule status',len(s['nfl_schedule'])==16 and sum(g['status']=='FINAL' for g in s['nfl_schedule'])==3)
points={t['team_id']:t['week_15']['current_points'] for t in s['teams']}
for m in s['matchups']:
    check('home fixture score '+str(m['home']),m['home_current']==points[m['home']])
    if m['away'] is not None:
        check('away fixture score '+str(m['away']),m['away_current']==points[m['away']])
for t in s['teams']:
    name=t['provider_team_name']; w=t['week_15']; rows=t['starters']
    done=[r for r in rows if r['nfl_game_status']=='FINAL']; pending=[r for r in rows if r['nfl_game_status']!='FINAL']
    check(name+' ten starters', len(rows)==10 and all(r['lineup_starter'] for r in rows))
    check(name+' completed points reconcile',round(sum(r['completed_fantasy_points'] for r in done),2)==w['current_points'])
    check(name+' completed/remaining split',len(done)==w['completed_starters'] and len(pending)==w['remaining_starters'])
    check(name+' pending and excluded flags',all(r['completed_fantasy_points'] is None for r in pending) and all(not r['lineup_starter'] for r in t['bench_and_ir']))
    check(name+' remaining projection reconciliation',abs(sum(r['retrieved_projection'] for r in pending)-w['remaining_retrieved_starter_projections'])<0.051)
check('baseline geometry',c['native_geometry']['width']==1080 and c['native_geometry']['height']==1920 and c['native_geometry']['format']=='PNG')
by_id={f['treatment_id']:f for f in c['folios']}
intent_ids={f['treatment_id'] for f in i['records']}
review=p['treatment_review']
check('reader and treatment count',c['proposed_reader_slots']==32 and len(by_id)==38 and len(review)==38 and set(by_id)==intent_ids=={r['treatment_id'] for r in review})
check('12 reference lens domains',len({r['domain'] for r in p['reviewed_reference_lenses']})==12)
check('no generation or actual outcome',p['active_generation_queue']==[] and p['actual_results'] is None and not p['render_authorized'] and not p['release_eligible'] and not p['physical_world_authority'] and not p['copy_mutated'] and p['truth_gate']['certified_results'] is None)
check('17 candidates 21 unchanged',p['summary']['visual_pacing_candidate']==17 and p['summary']['unchanged']==21)
for r in review:
    id=r['treatment_id']; f=by_id[id]
    check(id+' locked copy unchanged',r['locked_copy']==f['proposed_exact_copy'])
    check(id+' conditional guard unchanged',r['mode']==f['branch']['mode'] and r['required_certified_winner_team_id']==f['branch']['required_certified_winner_team_id'])
    check(id+' no actual result/render/release',r['actual_outcome'] is None and not r['render_authorized'] and not r['release_eligible'] and not f['ready_for_render'])
    if r['mode']!='SHARED_OUTCOME_NEUTRAL':
        check(id+' conditional treatment unchanged',r['proposed_visual_direction'] is None)
check('all 12 conditional treatments',sum(r['mode']=='CONDITIONAL_VICTORY' for r in review)==12)
check('P032 held',by_id['P032']['branch']['mode']=='ROUND_CERTIFIED_MODULAR_RESOLUTION')
truth=p['truth_gate']['truth_table']
pairs=[('11','12'),('5','6'),('2','3')]
check('eight truth permutations',{tuple(row['certified_winners']) for row in truth}==set(itertools.product(*pairs)))
for row in truth:
    check('distinct compatible P032 losers '+str(row['certified_winners']),len(set(row['eliminated_arrivals']))==3 and '8' not in row['eliminated_arrivals'] and all(set(pair)=={win,lose} for pair,win,lose in zip(pairs,row['certified_winners'],row['eliminated_arrivals'])))
print(json.dumps({'status':'PASS','checks':len(checks),'scope':'read-only source, snapshot arithmetic, contract copy/guard and truth-table validation; no finality or render authority'},indent=2))
