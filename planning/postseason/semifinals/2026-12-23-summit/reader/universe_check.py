"""Verify only Commissioner-scoped fiction. Never create a draw or mutate the registry."""
from pathlib import Path
import json,sys,subprocess,copy
here=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else here.parents[4]
sys.path.insert(0,str(root/'world/location-control-plane/adapters'))
from postseason_candidate_adapter import compile_postseason_candidate_packet
def read(f):return json.loads((here/f).read_text())
auth=read('editorial-authorization.json')
d=read('contract.json')
sites=['CAND-POST-CROWN-STAIR','CAND-POST-GROVE']
ids=['OBST-01-06','OBST-05-04']
def verify(a,c):
 assert a['scope']=='FICTION_ONLY' and a['edition']=='Week 16.2'
 assert [x['challenge_id'] for x in a['assignments']]==ids
 assert [x['venue'] for x in a['assignments']]==sites
 assert [x['positions'] for x in a['assignments']]==[[5,14],[16,25]]
 assert a['active_location_id'] is None and a['event_admission'] is False
 assert a['official_draw_selected'] is None and c['gate_states']['official_draw_selected'] is None
 assert all(t[k] is False for t in [a,c,*c['pages']] for k in ['render_authorized','release_eligible'])
 assert c['selection'] is None and c['gate_states']['active_loc_authority']=='HELD'
 for p in c['pages']:
  n=p['slot']; i=0 if 5<=n<=14 else 1 if 16<=n<=25 else None
  expected=None if i is None else dict(challenge_id=ids[i],candidate_venue=sites[i],scope='FICTION_ONLY')
  assert p.get('editorial_only')==expected
verify(auth,d)
for k,v in [('official_draw_selected',ids[0]),('active_location_id','LOC-POST-GROVE'),('render_authorized',True),('event_admission',True),('assignments',auth['assignments'][::-1])]:
 try:verify({**auth,k:v},d)
 except AssertionError:continue
 raise ValueError(k)
handles=[v+'::'+b['key'] for p in d['pages'] for s in p['shots'] for b in s.get('feature_bindings',[]) for v in b['candidate_venues']]
assert len(handles)==88 and len(set(handles))==20
access={}
for h in sites+['LOSERS_BEACH','BEACH_PAVILIONS','BEACH_PAVILIONS::COMMON_TAVERN','CAND-POST-LAST-FIELD']+sorted(set(handles)):
 r=compile_postseason_candidate_packet(h,2026,consumer='MEMO')
 assert r['status']=='DRAFT_CONTEXT_ONLY' and r['location'].get('active_location_id') is None
 assert not any(r[k] for k in ('active_world_writeback','render_eligible','publication_eligible'))
 access[h]=r['location']['access_status']
 assert access[h].startswith('HOLD')
js="""import {evaluatePhysicalFit} from './arena_physical_affordances.mjs'
import fs from 'node:fs'
const lib=JSON.parse(fs.readFileSync('OBSTACLE_LEXICON_120_V1.json')).obstacles
console.log(JSON.stringify(JSON.parse(process.argv[1]).map(x=>{
 const obstacle=lib.find(o=>o.id===x.challenge_id && o.name===x.name)
 return evaluatePhysicalFit({obstacle,venue_id:x.venue,round:'SF',year:2026})
})))"""
fits=json.loads(subprocess.check_output(['node','--input-type=module','-e',js,json.dumps(auth['assignments'])],cwd=root/'planning/postseason'))
assert len(fits)==2 and all(x['eligible'] and x['world_mutation']=='NONE' for x in fits)
print(json.dumps(dict(scope='DRAFT_CONTEXT_ONLY',feature_pairs=len(handles),distinct_features=len(set(handles)),negative_controls=5,access=access,compatibility=fits),indent=2))
