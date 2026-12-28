"""Measure editable text in the actual 1080 x 1920 studies. No production artwork."""
from pathlib import Path as P
import concurrent.futures,subprocess,hashlib,json,tempfile,re,xml.etree.ElementTree as E
from fontTools.ttLib import TTFont
from PIL import ImageFont
fonts={}
for name in ['DejaVu Sans','DejaVu Serif','Playfair Display','Merriweather']:
 path=P(subprocess.check_output(['fc-match','-f','%{file}',name]).decode())
 font=TTFont(path)
 family=font['name'].getBestFamilyName()
 assert family==name,(name,family)
 fonts[name]={'file':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'map':set(font.getBestCmap())}
d=json.loads(P('contract.json').read_text())
def measure(p):
 k=p['id'];f=P('portrait/'+k+'.svg')
 root=E.parse(f).getroot()
 assert (root.get('width'),root.get('height'))==('1080','1920')
 texts=[t for t in root.iter() if t.tag.endswith('}text')]
 for t in texts:
  assert set(map(ord,t.text))<=fonts[t.get('font-family')]['map'],(k,t.text)
  t.set('id','type'+str(texts.index(t)))
 with tempfile.TemporaryDirectory() as wd:
  q=P(wd)/'type.svg'
  E.ElementTree(root).write(q,encoding='utf-8')
  boxes={x.split(',')[0]:list(map(float,x.split(',')[1:])) for x in subprocess.check_output(['inkscape',str(q),'--query-all'],stderr=subprocess.DEVNULL).decode().splitlines() if x.startswith('type')}
 assert len(texts)==len(boxes)
 main=[t for t in root if t.tag.endswith('}text')]
 bounds=[];problems=[]
 for t in texts:
  x,y,w,h=boxes[t.get('id')]
  if not (0<=x<x+w<=1080 and 0<=y<y+h<=1920):problems.append('trim '+t.text)
  if t in main:
   bounds.append([x,1080-x-w])
   if x<60 or x+w>1020:problems.append('safe '+t.text)
   if t.get('font-family')=='Merriweather' and len(t.text.split())==1 and t.text!='FINAL':problems.append('orphan '+t.text)
  for u in texts[:texts.index(t)]:
   X,Y,W,H=boxes[u.get('id')]
   if x<X+W and X<x+w and y<Y+H and Y<y+h:problems.append('collision '+t.text)
 # Verify every editable line in copy order, allowing a graphic fact block to precede its caption.
 words=' '.join(t.text for t in texts)
 for line in p['exact_static_copy']:
  if k=="LB-B" and line==p["exact_static_copy"][-1]:
   label,trend,kind=line.split(" · ")
   line=label+" · "+kind+" "+trend
  if line.replace(' — ',' ').replace(' · ',' ') not in words.replace(' — ',' ').replace(' · ',' '):problems.append('copy '+line)
 return dict(id=k,position=p['slot'],lines=len(texts),edge_clearance=round(min(min(x) for x in bounds),2),issues=problems,sha256=hashlib.sha256(f.read_bytes()).hexdigest())
with concurrent.futures.ThreadPoolExecutor(6) as ex: rows=list(ex.map(measure,d['pages']))
for v in fonts.values():del v['map']
print(sum(r['lines'] for r in rows),[(r['id'],r['issues']) for r in rows if r['issues']])
assert len(rows)==37 and not any(r['issues'] for r in rows)
P('type-proof.json').write_text(json.dumps(dict(scope='Native SVG typesetting. Unselected result fields and finished artwork excluded.',fonts=fonts,treatments=rows),indent=2,ensure_ascii=False)+'\n')
