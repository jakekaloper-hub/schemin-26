from pathlib import Path as P
import re,json,subprocess,concurrent.futures,tempfile,xml.etree.ElementTree as E,base64
from PIL import Image,ImageDraw,ImageFont
from io import BytesIO
d=json.load(open('contract.json'))
m=json.load(open('rehearsal.json'))
def inspect(p):
 id=p['id']
 with tempfile.TemporaryDirectory() as td:
  f=P(td)/'check.svg'
  s=P('portrait/'+id+'.svg').read_text()
  f.write_text(re.sub('<text ',lambda a:'<text id="measure'+str(a.start())+'" ',s))
  res=subprocess.check_output(['inkscape',str(f),'--query-all'],stderr=subprocess.DEVNULL).decode()
  r=[list(map(float,x.split(',')[1:])) for x in res.splitlines() if x.startswith('measure')]
  assert len(r)==s.count('<text '),(id,len(r))
  errors=[]
  for i,(x,y,w,h) in enumerate(r):
   if x<0 or y<0 or x+w>1080 or y+h>1920:errors.append([i,x,y,w,h])
   for X,Y,W,H in r[i+1:]:
    if x<X+W and X<x+w and y<Y+H and Y<y+h:errors.append([i,x,y,X,Y])
  imgs=[]
  for mode in [0,1]:
   if mode:f.write_text(re.sub('<text .*?</text>','',s,flags=re.S))
   data=subprocess.check_output(['inkscape',str(f),'-w','390','--export-type=png','-o','-'],stderr=subprocess.DEVNULL)
   diag=Image.open(BytesIO(data)).convert('RGB')
   dest=P('/tmp/phone9')
   dest.mkdir(exist_ok=True)
   diag.save(dest/(id+('-silent' if mode else '')+'.png'))
   diag.thumbnail((210,374),Image.Resampling.LANCZOS)
   imgs.append(diag)
  return (id,imgs,errors,len(r))
with concurrent.futures.ThreadPoolExecutor(6) as ex:res=list(ex.map(inspect,d['pages']))
print(sum(x[3] for x in res),[(a,c) for a,b,c,e in res if c])
thumbs={a:b for a,b,c,e in res}
def wall(keys,mode,title):
 img=Image.new('RGB',(1340,77+405*((len(keys)+5)//6)),'#0c131b')
 draw=ImageDraw.Draw(img)
 face=ImageFont.truetype('DejaVuSans.ttf',18)
 draw.text((15,21),'THE ISLAND NARROWS   /   '+title+'   /   BLOCKING ONLY     •     OUTCOMES HELD',font=face,fill='#dec492')
 for i,k in enumerate(keys):
  x,y=(i%6)*221+12,405*(i//6)+66
  img.paste(thumbs[k][mode],(x,y))
  draw.text((x,y+376),f"{m[k]['position']:02}   {k}",fill='#c6d1d2',font=face)
 return img
# One wall contains all positions and alternate endings. Sorting is by reader slot without a preferred path.
for mode,name in enumerate(['wall','silent']):
 img=wall(list(thumbs),mode,'SILENT' if mode else '37 TREATMENTS')
 buff=BytesIO();img.save(buff,'JPEG',quality=73,subsampling=2)
 w,h=img.size
 P(name+'.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}"><image width="{w}" height="{h}" xlink:href="data:image/jpeg;base64,'+base64.b64encode(buff.getvalue()).decode()+'"/></svg>')
 img.thumbnail((860,1900));img.save('/tmp/'+name+'-s.png')
assert not any(c for a,b,c,e in res)
P('measures.json').write_text(json.dumps({a:e for a,b,c,e in res},indent=2))
