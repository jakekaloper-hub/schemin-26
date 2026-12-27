import pathlib,subprocess,concurrent.futures,xml.etree.ElementTree as E,re,json
P=pathlib.Path
def check(f):
 raw=f.read_text();E.fromstring(raw)
 t=P('/tmp')/f.name
 t.write_text(re.sub('<text ',lambda m:'<text id="q'+str(m.start())+'" ',raw))
 a=subprocess.check_output(['inkscape',str(t),'--query-all'],stderr=subprocess.DEVNULL).decode()
 b=[list(map(float,l.split(',')[1:])) for l in a.splitlines() if l.startswith('q')]
 assert len(b)==raw.count('<text ')
 errors=[]
 for i,(x,y,w,h) in enumerate(b):
  if x<0 or y<0 or x+w>1594 or y+h>int(E.fromstring(raw).get('height'))-4:errors.append([i,x,y,w])
  for X,Y,W,H in b[i+1:]:
   if x<X+W and X<x+w and y<Y+H and Y<y+h:errors.append([i,x,y,X,Y])
 return dict(board=f.stem,boxes=len(b),errors=errors)
with concurrent.futures.ThreadPoolExecutor(6) as pool:
 checks=list(pool.map(check,sorted(P('boards').glob('LB*.svg'))))
print(sum(c['boxes'] for c in checks),[c for c in checks if c['errors']])
assert len(checks)==6 and not any(x['errors'] for x in checks)
d=json.loads(P('contract.json').read_text())
pages={p['id']:p for p in d['pages']}
assert len(pages)==37 and d['selection'] is None and not d['render_authorized']
assert len({s['beat_id'] for p in pages.values() for s in p['shots']})==109
for p in pages.values():
 E.parse(p['board'])
 assert not p['render_authorized'] and not p['release_eligible']
def layers(p,i):
 frame=[n for n in E.parse(p['board']).getroot() if n.get('data-layer')=='frame'][i]
 return sorted(n.get('data-layer') for n in frame if n.get('data-layer'))
assert sorted(sum([layers(pages['LB-A'],i) for i in range(3)],[]))==sorted('JMRCELZWK')
assert layers(pages['LB-B'],1)==sorted('ZLK')
tests={}
def test(seq,c,g):
 a=[pages[k] for k in seq]
 assert [p['slot'] for p in a]==list(range(1,31))
 assert sum(len(p['shots']) for p in a)==88
 for n,w in [(13,c),(14,c),(24,g),(25,g)]:
  assert a[n-1]['id'].endswith('-W'+str(w))
 assert a[3]['id']=='LB-A' and a[14]['id']=='LB-B'
 p=a[27]
 assert p['winners']==[c,g] and p['arrivals']==[{8:12,12:8}[c],{3:6,6:3}[g]]
 l,r=[{8:'B',12:'D',3:'H',6:'P'}[i] for i in p['arrivals']]
 assert layers(p,0)==[l] and layers(p,1)==[r] and layers(p,2)==sorted('JMCELZWK'+l+r)
 assert len(set(p['cast']))==10
 assert a[-1]['id']=='R2-P027'
assert len(d['paths'])==4
for key,seq in d['paths'].items():
 c,g=map(int,re.findall(r'\d+',key))
 test(seq,c,g)
 for i in [12,13,23,24,27]:
  bad=seq.copy()
  bad[i]=next(s[i] for s in d['paths'].values() if s[i]!=seq[i])
  try:test(bad,c,g)
  except AssertionError:continue
  raise ValueError('mismatched path accepted')
 tests[key]=dict(positions=30,shots=88,cast=10,arrivals=pages[seq[27]]['cast'][-2:],rejected_swaps=5)
P('qa.json').write_text(json.dumps(dict(paths=tests,boards=checks,scope='Source sequence, character layers, SVG text bounds only. Native art, final facts, location and render held.'),indent=2))
print(tests)
from PIL import ImageFont
font=ImageFont.truetype(subprocess.check_output(['fc-match','-f','%{file}','Merriweather']).decode(),44)
fit={}
for p in pages.values():
 if p['slot'] not in [4,15,26,28]:continue
 rows=[]
 for para in p['exact_static_copy'][2:]:
  assert para in P('README.md').read_text()
  line=''
  for word in para.split():
   if font.getlength((line+' '+word).strip())>944:
    rows.append(line)
    line=''
   line=(line+' '+word).strip()
  rows.append(line)
 h=56*len(rows)+10*(len(p['exact_static_copy'])-3)
 fit[p['id']]=dict(lines=rows,body_height=h,max_width=max(round(font.getlength(q),1) for q in rows))
 assert h<= (430 if p['slot']==26 else 720) and fit[p['id']]['max_width']<=944
assert 'BROCK PURDY UNDER 20.0' in str(pages['LB-A'])
assert P('boards/LB-B.svg').read_text().count('THE LOOK BOOK HEIST')==2
for p in pages.values():
 if 'direction_note' in p:assert not re.search(r'\$|\+423|\+325|\+200',str(p))
q=json.loads(P('qa.json').read_text())
q.update(copyfit=fit,fit_scope='Body only, Merriweather 44 on 1080, equivalent 15.89 px at 390. Width 944. Reserve 720 vertical for Beach, 430 for P026. Schematic, no raster.')
P('qa.json').write_text(json.dumps(q,indent=2,ensure_ascii=False))
print({k:v['body_height'] for k,v in fit.items()})
