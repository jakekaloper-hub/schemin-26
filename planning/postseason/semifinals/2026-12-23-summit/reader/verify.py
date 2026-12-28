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
 checks=list(pool.map(check,sorted(P('boards').glob('*.svg'))))
print(sum(c['boxes'] for c in checks),[c for c in checks if c['errors']])
assert len(checks)==37 and not any(x['errors'] for x in checks)
d=json.loads(P('contract.json').read_text())
pages={p['id']:p for p in d['pages']}
assert len(pages)==37 and d['selection'] is None and not d['render_authorized']
assert len({s['beat_id'] for p in pages.values() for s in p['shots']})==109
for p in pages.values():
 E.parse(p['board'])
 assert not p['render_authorized'] and not p['release_eligible']
def layers(p,i):
 frame=[n for n in E.parse(p['board']).getroot() if n.get('data-layer')=='frame'][i]
 return sorted(n.get('data-layer') for n in frame if len(n.get('data-layer',''))==1)
assert sorted(sum([layers(pages['LB-A'],i) for i in range(3)],[]))==sorted('JMRCELZWK')
assert layers(pages['LB-B'],1)==sorted('ZLK')
tests={}
def test(seq,c,g,omit_retriever=False):
 a=[pages[k] for k in seq]
 assert [p['slot'] for p in a]==list(range(1,31))
 assert sum(len(p['shots']) for p in a)==88
 for n,w in [(13,c),(14,c),(24,g),(25,g)]:
  assert a[n-1]['id'].endswith('-W'+str(w))
 assert a[3]['id']=='LB-A' and a[14]['id']=='LB-B'
 p=a[27]
 assert p['winners']==[c,g] and p['arrivals']==[{8:12,12:8}[c],{3:6,6:3}[g]]
 l,r=[{8:'B',12:'D',3:'H',6:'P'}[i] for i in p['arrivals']]
 group=layers(p,2)
 if omit_retriever:group.remove('R')
 assert layers(p,0)==[l] and layers(p,1)==[r] and group==sorted('JMRCELZWK'+l+r)
 assert len(set(p['cast']))==10
 assert a[-1]['id']=='R2-P027'
assert len(d['paths'])==4
for key,seq in d['paths'].items():
 c,g=map(int,re.findall(r'\d+',key))
 test(seq,c,g)
 try:test(seq,c,g,True)
 except AssertionError:pass
 else:raise AssertionError('lost retriever accepted')
 clocks=[pages[k]["time"] for k in seq]
 assert clocks==sorted(set(clocks)) and all(pages[k]["png_plan"]["status"]=="HELD" for k in seq)
 for i in [12,13,23,24,27]:
  bad=seq.copy()
  bad[i]=next(s[i] for s in d['paths'].values() if s[i]!=seq[i])
  try:test(bad,c,g)
  except AssertionError:continue
  raise ValueError('mismatched path accepted')
 tests[key]=dict(positions=30,shots=88,cast=10,companion_retriever=1,missing_retriever_rejected=True,arrivals=pages[seq[27]]['cast'][-2:],rejected_swaps=5)
P('qa.json').write_text(json.dumps(dict(paths=tests,boards=checks,scope='Source sequence, character layers, SVG text bounds only. Native art, final facts, location and render held.'),indent=2))
print(tests)
from PIL import ImageFont
font=ImageFont.truetype(subprocess.check_output(['fc-match','-f','%{file}','Merriweather']).decode(),44)
fit={}
for p in pages.values():
 if p['slot'] not in [4,15,26,27,28,29,30]:continue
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
 assert h<= (430 if p['slot'] in (26,27,29,30) else 720) and fit[p['id']]['max_width']<=944
assert 'BROCK PURDY UNDER 20.0' in str(pages['LB-A'])
assert P('boards/LB-B.svg').read_text().count('THE LOOK BOOK HEIST')==2
for p in pages.values():
 if 'direction_note' in p:assert not re.search(r'\$|\+423|\+325|\+200',str(p))
q=json.loads(P('qa.json').read_text())
q.update(copyfit=fit,fit_scope='Body only, Merriweather 44 on 1080, equivalent 15.89 px at 390. Width 944. Reserve 720 vertical for Beach, 430 for revised close. Schematic, no raster.')
P('qa.json').write_text(json.dumps(q,indent=2,ensure_ascii=False))
print({k:v['body_height'] for k,v in fit.items()})
# Layout arithmetic, not a raster proof. Never inject sample scores into reader copy.
def measure(text,font,width):
 lines=[]
 for para in text:
  row=''
  for token in para.split():
   candidate=(row+' '+token).strip()
   if font.getlength(candidate)>width:
    assert row
    lines.append(row)
    row=token
   else:row=candidate
  if row:lines.append(row)
 assert all(font.getlength(x)<=width for x in lines)
 return lines
display=ImageFont.truetype(subprocess.check_output(['fc-match','-f','%{file}','Playfair Display']).decode(),58)
layouts={}
for p in pages.values():
 n=p['slot']
 titles=measure(p['exact_static_copy'][:2],display,944)
 body=measure(p['exact_static_copy'][2:],font,944)
 dynamic=[]
 if n in (14,25):
  assert p['deterministic_data_fields']['values'] is None
  dynamic=[x+'   888.88' for x in p['deterministic_data_fields']['labels']]
 if n==27:
  assert p['deterministic_data_fields']['semifinal_loser_ids'] is None
  dynamic=['Three Dreaded Snake']*10
 if n==29:
  assert p['deterministic_data_fields']['winner_team_ids'] is None
  dynamic=['Three Dreaded Snake']*2
 reserve=measure(dynamic,font,944)
 h=len(titles)*74+len(body)*56+len(reserve)*56+10*(len(p['exact_static_copy'])-3)
 assert h<1784,(n,h)
 layouts[p['id']]=dict(title_rows=len(titles),body_rows=len(body),reserved_rows=len(reserve),free_vertical_px=1784-h)
assert len(layouts)==37
q.update(position_tests=layouts,limits='Text-only 1080x1920 estimate, 68px safe edges, 58px title, 44px body. Width tests use nonprinting samples only. Remaining height assumes vertical stacking. Images, wraps around figures, actual names and score widths require proof.',clock='All four paths strictly increasing')
P('qa.json').write_text(json.dumps(q,indent=2,ensure_ascii=False))
print(sorted((v['free_vertical_px'],k) for k,v in layouts.items())[:6])
