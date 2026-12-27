from pathlib import Path as P
import json,hashlib,xml.etree.ElementTree as ET
d=json.load(open('../R2_APPROVED_27_FOLIO_CONTRACT.json'))
m=json.load(open('lineage.json'))
v=json.load(open('validation.json'))
assert len(m)==31 and len(set(p['slot'] for p in d['pages']))==27
assert all(t['rejected'] for t in v['negative']) and len(v['negative'])==10
assert all(t['folios']==27 and t['shots']==79 for t in v['positive']['paths']) and len(v['positive']['paths'])==4
bounds=json.load(open('bounds.json'))
assert len(bounds)==31 and not any(b['errors'] for b in bounds)
n=0
for p,t in zip(d['pages'],m):
 assert t['id']==p['id'] and t['condition']==p.get('condition')
 b=P(t['id']+'.svg').read_bytes()
 assert hashlib.sha256(b).hexdigest()==t['study_sha256']
 e=ET.fromstring(b)
 for s in p['shots']:
  g=e.find(".//*[@data-layer='%s']"%s['beat_id'])
  assert g is not None
  layers=[i.get('data-layer','') for i in g.iter()]
  if s['contact']:n+=1
  if any(l.startswith('P-') for l in layers):assert layers.count('serpent')==3
  if s['beat_id']=='R2-012W12B':assert 'B-release' in layers
  if s['beat_id'] in ['R2-022W3C','R2-022W6C']:assert 'prop-P' in layers and 'prop-S' in layers and sum(l.endswith('-flag') for l in layers)==1
  if s['beat_id']=='R2-011A':assert 'grip-B' in layers and 'grip-D' in layers
  if p['slot']>=24:assert not any(l.startswith(('P-','B-','S-','D-')) for l in layers)
assert n==19
print('Source checks passed.',sum(b['boxes'] for b in bounds),'text regions.')
