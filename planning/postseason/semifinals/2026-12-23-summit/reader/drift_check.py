"""Check the approved rehearsal cues. A schematic test cannot approve final art."""
from pathlib import Path
import json,hashlib
import xml.etree.ElementTree as E
def read(f):return json.loads(Path(f+'.json').read_text())
c=read('contract')
assert not c['selection'] and not c['render_authorized']
assert [len(v) for v in read('week15-sources').values()]==[12,33]
pages={p['id']:p for p in c['pages']}
assert len(pages)==37 and len(c['paths'])==4
for t in read('type-proof')['treatments']:
 assert not t['issues'] and t['sha256']==hashlib.sha256(Path('portrait',t['id']+'.svg').read_bytes()).hexdigest()
for seq in c['paths'].values():
 hits=[(i,k) for i,k in enumerate(seq,1) if 'byars got duckhooked' in ' '.join(pages[k]['exact_static_copy']).lower()]
 assert hits==([(13,'R2-P012-W12')] if seq[12].endswith('W12') else [])
for k,p in pages.items():
 s=Path(p['board']).read_text()
 assert 'green vest' not in read('continuity')[k]['wardrobe']
 for g in E.fromstring(s).iter():
  name=g.get('data-layer','')
  if not any(a.get('data-layer')=='torso' for a in g):continue
  cue={'B':'championship-plate','D':'island-floral','P':'bronze-chain','S':'#9c2d36'}[name[0]]
  assert cue in E.tostring(g,encoding='unicode'),(k,name)
for t in read('update-2121')['teams']:
 assert t['result']=='UNDECIDED' and len(t['starters'])==10 and round(sum(s for _,s in t['starters']),2)==t['score']
print('PASS • 45 source records, all cast studies, conditional joke, lettering digests and scoring totals')
