from pathlib import Path as P
import re,json,hashlib,statistics as st
def load(x):return json.loads(P(x+'.json').read_text())
d=load('contract');m=load('rehearsal');measure=load('measures')
notes=P('README.md').read_text()
pages={p['id']:p for p in d['pages']}
assert not any(d[k] for k in ['selection','render_authorized','release_eligible'])
assert len(pages)==37 and set(pages)==set(m)==set(measure)
for k,p in pages.items():
 s=P('portrait/'+k+'.svg').read_text()
 assert m[k]['source_sha256']==hashlib.sha256(P(p['board']).read_bytes()).hexdigest()
 assert all(t in notes for t in p['exact_static_copy'][2:])
 assert [v['beat_id'] for v in p['shots']]==re.findall('data-beat="(.*?)"',s)
 assert s.count('<text ')==measure[k]
 assert 'TBD' not in s and '888.88' not in s
 for n in ['performance','continuity','light']:assert all(load(n)[k].values())
for n in (13,14,24,25,28):
 group=[x for x in m.values() if x['position']==n]
 assert len({tuple(x['swatches']) for x in group})==1
 assert len(set(x['time'] for x in group))==1
for r in d['paths'].values():
 assert len(r)==30 and sum(len(m[k]['frames']) for k in r)==88
 assert len({m[k]['family'] for k in r})==5
 assert ('byars got duckhooked' in str(pages[r[12]]['exact_static_copy']))==r[12].endswith('W12')
 assert 'semifinal was over' in str(pages[r[23]]['exact_static_copy'])
 assert 'two who’d lost' in str(pages[r[27]]['exact_static_copy'])
assert '2018 FINAL · Kardiac Kids 160.69 — Christopher Columbus 153.26' in str(pages['R2-P004'])
assert '2018 SEMIFINAL' not in notes
assert 'HIST-POST-2018-FINAL-1' in P('../W16_CORRECTIVE_GATE.md').read_text()
# Read the season table, exactly two decimal points per score.
rows=[s for s in P('../studies/SEASON.md').read_text().splitlines() if re.match(r'^\| \d+ \| [WL] ',s)]
def scores(team):
 return [tuple(int(a.replace('.','')) for a in re.findall(r'\d+\.\d\d',r.split('|')[team+2])[:2]) for r in rows[:14]]
h,dck,j,t=map(scores,range(4))
def win(a):return [x>y for x,y in a]
assert [sum(win(x)) for x in [h,dck,j,t]]==[10,9,10,8]
assert [sum(win(x[:5])) for x in [h,dck,j,t]]==[3,2,2,2]
assert sum(win(j[5:]))==8 and all(win(j[-6:])) and all(win(t[-4:]))
assert [sum(p for p,q in x) for x in [h,dck,j,t]]==[220029,214662,226171,186454]
assert [x-y for x,y in [h[5],h[9],j[8],t[5],t[6]]]==[12,8109,610,37,-32]
assert t[9][0]==8278 and 226171-186454==39717 and 220029-214662==5367
assert 15220-15180==40
print('Pass • 37 studies, matched copy and beat order, four neutral paths, color/time parity and historical arithmetic')
for k,p in pages.items():
 assert p['sunday'] in notes and p['sunday'] in P('DIRECTION.md').read_text()
 import xml.etree.ElementTree as ET
 beats=[g for g in ET.parse('portrait/'+k+'.svg').iter() if g.get('data-beat')]
 assert len(beats)==len(p['shots'])
 assert all(any(g.get('data-layer','').startswith('environment-') for g in b.iter()) for b in beats)
for seq in d['paths'].values():
 a,b,c,e=[pages[seq[i-1]]['exact_static_copy'] for i in (4,15,26,28)]
 assert 'house lost' in a[2] and 'BROCK PURDY UNDER 20.0' in a
 assert 'Parlay graveyard' in str(b) and '310.37' in b[-1] and '311½' in b[-1] and '319.99' in b[-1]
 assert 'By how many?' in str(c) and 'cord go slack' in str(e)
 assert 'Merry Christmas, boys.' in e[-1] and 'shades down' not in str(e)
assert 'four-open-parlays' in P('boards/LB-B.svg').read_text()
print('Beach continuity passed across all four routes')

# Recheck specific failure modes, independently of numerical review.
for key,p in pages.items():
 root=ET.parse('portrait/'+key+'.svg')
 ids=[g.get('id') for g in root.iter() if g.get('id')]
 assert len(ids)==len(set(ids)),key
 for i in root.iter():
  for val in i.attrib.values():
   assert all(v in ids for v in re.findall(r'url\(#([^)]+)\)',val)),key
 assert [i.get('data-beat') for i in root.iter() if i.get('data-beat')]==[x['beat_id'] for x in p['shots']]
 if p['slot'] in (3,5,17,27):
  layer='known-exits' if p['slot']==27 else 'typeset-receipts'
  assert sum(g.get('data-layer')==layer for g in root.iter())==(2 if p['slot']==27 else 1)
 if key.startswith('LB-C'):
  for actor in root.iter():
   if actor.get('data-layer') in ['B','D','P','H','K','L','J']:
    assert sum(g.get('data-layer','').startswith('hand-') for g in actor.iter())==2,(key,actor.attrib)
  assert sum(g.get('data-layer')=='arrival-towel' for g in root.iter())==2*int(8 in p['arrivals'])
for k in ('R2-P014','R2-P019'):
 assert sum(g.get('data-layer')=='serpent' for g in ET.parse('portrait/'+k+'.svg').iter())==(6 if k=='R2-P014' else 9)
assert not any(q['errors'] for q in load('qa')['boards'])
import regrade
regrade.run()
