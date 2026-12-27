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
 checks=list(pool.map(check,sorted(P('.').glob('R2*.svg'))))
print(sum(c['boxes'] for c in checks),[c for c in checks if c['errors']])
P('bounds.json').write_text(json.dumps(checks,indent=2))
