from pathlib import Path
import json
def read(k):return json.loads(Path(k+'.json').read_text())
d=read('contract')
a=read('combat')
assert len(a)==24
for p in d['pages']:
 k=p['id']
 if k not in a:continue
 assert len(a[k])==3 and a[k]==[s['combat_direction'] for s in p['shots']]
 for cue in a[k]:
  for f in ['README.md','DIRECTION.md']:assert cue in Path(f).read_text(),cue
for seq in d['paths'].values():
 assert sum(k in a for k in seq)==20
 assert 'arbiter' in a[seq[23]][1]
 assert 'marker' in a[seq[23]][1]
 for idx in [5,6,10,12]:
  p=next(p for p in d['pages'] if p['id']==seq[idx])
  assert ['first','second','third','fourth'][[5,6,10,12].index(idx)]+' knock' in ' '.join(p['exact_static_copy'])
assert Path('portrait/R2-P015.svg').read_text().count('data-layer="equal-map"')==2
for k in ['W3','W6']:assert 'marker-control' in Path('portrait/R2-P022-'+k+'.svg').read_text()
t={p['team']:p for p in read('combat-refresh')['teams']}
for p in t.values():
 assert p['result']=='UNDECIDED' and len(p['starters'])==10 and round(sum(a for _,a in p['starters']),2)==p['points']
assert round(t[3]['points']-t[6]['points'],2)==66.34
assert round(t[8]['projection']+t[12]['projection'],2)==318.40
print('PASS • 72 cues, four knocks per route, maps, marker, four starter totals')
