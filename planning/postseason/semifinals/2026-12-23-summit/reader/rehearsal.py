"""Portrait schematic preflight. No final images or result selection."""
import environment,framing
from functools import lru_cache
import json,re,subprocess,html,hashlib,concurrent.futures
import xml.etree.ElementTree as E
from pathlib import Path as P
from PIL import ImageFont
E.register_namespace('','http://www.w3.org/2000/svg')
def load(f):return json.loads(P(f+'.json').read_text())
d=load('contract')
pages={p['id']:p for p in d['pages']}
fam={'Hero':[1,5,11,13,16,21,24],'Sequence':[6,7,8,10,18,19,20,22],'Environment':[4,12,23,30],'Evidence':[2,3,9,14,15,17,25,27,29],'Aftermath':[26,28]}
assert sorted(sum(fam.values(),[]))==list(range(1,31))
light,ct,perf=map(load,['light','continuity','performance'])
assert set(light)==set(ct)==set(perf)==set(pages)
P('portrait').mkdir(exist_ok=True)
metrics={}
@lru_cache(None)
def font(name,size):
 return ImageFont.truetype(subprocess.check_output(['fc-match','-f','%{file}',name]).decode(),size)
def block(t,face,size,step,c):
 f=font(face,size);rows=[];line=''
 for word in t.split():
  if f.getlength((line+' '+word).strip())>925:
   rows.append(line);line=''
  line=(line+' '+word).strip()
 rows.append(line)
 # Balance the last pair without changing copy, point size or shot geometry.
 if len(rows)>1 and (len(rows[-1].split())==1 or f.getlength(rows[-1])<340):
  words=' '.join(rows[-2:]).split()
  options=[]
  for j in range(1,len(words)):
   a,b=' '.join(words[:j]),' '.join(words[j:])
   x,y=f.getlength(a),f.getlength(b)
   if max(x,y)<=925 and not b.startswith(('·','—')) and not a.endswith(('·','—')):
    options.append((abs(x-y)+(1000 if len(words)-j==1 else 0),a,b))
  if options:rows[-2:]=min(options)[1:]
 assert all(x and f.getlength(x)<=932 for x in rows)
 return (rows,face,size,step,c)
def rect(x,y,w,h,c):out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
def place(i,x,y,w,h):
 raw=E.tostring(frames[i],encoding='unicode')
 raw=re.sub('<text .*?</text>','',raw,flags=re.S)
 raw=re.sub(' transform="translate[^"]+"','',raw,count=1)
 # Restore plotted labels only on the jersey and on the open book. Other facts live in the measured text zone.
 if n in (5,15,30):
  raw=E.tostring(frames[i],encoding='unicode')
  raw=re.sub(' transform="translate[^"]+"','',raw,count=1)
  if (n==5 and i==0) or (n==15 and i!=2):raw=re.sub('<text .*?</text>','',raw,flags=re.S)
 if n==15:
  raw=re.sub('<text [^>]*y="403".*?</text>','',raw)
 if n==1:
  # One continuous portrait cover made from the four original actor groups.
  actors=[a for a in frames[0].iter() if a.get('data-layer') in ('B-guard','D-guard','S-guard','P-guard')]
  assert len(actors)==4
  for j,actor in enumerate(actors):
   actor.set('transform',f'translate({235+610*(j%2)} {549+650*(j//2)}) scale({(-1 if j%2 else 1)*1.58} 1.58)')
  raw='<path d="M0 0H1080V550L0 750Z" fill="#344a5b"/><path d="M0 757L1080 557V1270H0Z" fill="#203e3b"/>'
  for xx in range(0,1080,180):
   raw+=f'<path d="M{xx} 450V121Q{xx+90} -83 {xx+180} 121V450" stroke="#223543" stroke-width="23" fill="none"/><path d="M{xx} 1250l27 -488 18 -44 16 532Z" fill="#142d2b"/>'
  raw+='<path d="M0 752L1080 552" stroke="#bd955a" stroke-width="4"/>'+''.join(E.tostring(q,encoding='unicode') for q in actors)
  raw=environment.apply(id,p,raw,i)
  out.append(f'<svg data-beat="R2-001A" x="0" y="{y}" width="{w}" height="{h}" viewBox="0 0 1080 1270">{raw}</svg>')
  zones.append([i,x,y,w,h]);return
 raw=environment.apply(id,p,raw,i)
 raw,window=framing.panel(n,i,frames[i],w,h,raw,cp,font)
 u,v,ww,hh=map(int,window.split())
 scale=min(w/ww,h/hh)
 xx=x+(w-scale*ww)/2-u*scale
 yy=y+(h-scale*hh)/2-v*scale
 out.append(f'<defs><clipPath id="cut{i}"><rect x="{u}" y="{v}" width="{ww}" height="{hh}"/></clipPath></defs>')
 out.append(f'<g data-beat="{p["shots"][i]["beat_id"]}" transform="translate({xx} {yy}) scale({scale})" clip-path="url(#cut{i})">'+raw+'</g>')
 zones.append([i,x,y,w,h])
def textblock(a,y):
 rows,face,size,step,c=a
 for t in rows:
  out.append(f'<text x="68" y="{y+size}" font-family="{face}" font-size="{size}" fill="{c}">{html.escape(t)}</text>')
  y+=step
 return y
deck=['# Director’s book · The Island Narrows','One reader. Each study ID retains its original source number. Positions control order. [Review](REGRADE.md) · [Reader](README.md) · [Light](light.json) · [Continuity](continuity.json) · [Inklings](ink.md).','']
for id,p in pages.items():
 n=p['slot'];family=next(k for k in fam if n in fam[k])
 l=light[id];c=ct[id];v=perf[id];pal=l['palette']
 assert len(pal) in (5,6) and all(re.fullmatch('#[A-Fa-f0-9]{6}',q) for q in pal)
 raw=P(p['board']).read_text()
 fr=E.fromstring(raw)
 frames=[q for q in fr if q.get('data-layer') in ['frame']+[s['beat_id'] for s in p['shots']]]
 assert len(frames)==len(p['shots'])
 out=['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><title>Preproduction study · held</title><defs><clipPath id="frame"><rect width="1020" height="440"/></clipPath><clipPath id="half"><rect width="510" height="440"/></clipPath></defs>']
 zones=[]
 rect(0,0,1080,1920,pal[0])
 out.append('<g opacity=".16" data-layer="light-spill">')
 # Pigment extends through the caption margins. No additional camera view.
 for j in range(20):
  yy=250+59*j
  out.append(f'<path d="M0 {yy}Q360 {yy-122} 1080 {yy+210}" stroke="{pal[1]}" stroke-width="58" fill="none"/>')
 out.append('</g>')
 rect(68,35,944,3,pal[2])
 gold='#f0c784';fg='#f8f3e6'
 cp=p['exact_static_copy']
 head=[block(cp[0],'DejaVu Sans',32,50,gold),block(cp[1],'Playfair Display',68 if n!=1 else 89,87 if n!=1 else 112,fg)]
 if n==30:head=head[:1]
 body=[block(t,'Merriweather',44,58,gold if (t.startswith(('“','20','#','BROCK','FINAL','REGULAR')) or ' · ' in t) else fg) for t in cp[2:]]
 if n==2:
  body[1]=(re.split(r' (?=One of them)',cp[3]),'Merriweather',42,58,fg)
 if n==9:
  body[-2:]=[([t.split(' · ')[0],t.split(' · ')[1]],'DejaVu Sans',40,53,gold) for t in cp[-2:]]
 if n==15:
  line,trend,kind=cp[-1].split(' · ')
  body[-1]=([line+' · '+kind,trend],'DejaVu Sans',40,54,gold)
  assert all(font('DejaVu Sans',40).getlength(t)<=944 for t in body[-1][0])

 if n in (3,5,17):body=body[:{3:2,5:3,17:2}[n]]
 reserve={14:2,25:2,27:2,29:2}.get(n,0)
 def height(items):return sum(len(a[0])*a[3]+8 for a in items)
 top=55
 for a in head:top=textblock(a,top)+8
 rect(68,top,944,2,gold);top+=18
 free=1852-top-height(body)-reserve*56-(30 if n==2 else 0)
 assert free>590,(id,free)
 def copy(items):
  global top
  for a in items:top=textblock(a,top)+8
 def pics(how,h):
  global top
  if len(how)==1:place(how[0],0,top,1080,h-12)
  else:
   for j,b in enumerate(how):place(b,j*546,top,534,h-12)
  top+=h
 if n==1:
  copy(body[:1]);pics([0],free);copy(body[1:])
 else:
  # Always preserve A, B, C read order. Wide masters keep the entire action.
  first=n in (2,3,5,11,12,16,17,21,23,26,30)
  if n in (2,5,17):copy(body[:1]);body=body[1:]
  if n==2:
   # Both arenas and their unresolved rails precede the complete source entries.
   first=False
  if n in (11,12,13,21,23,24,30):
   sizes=[.39,.27,.34] if n in (11,12,16,21,23) else [.265,.285,.45]
   if n==30:sizes=[.33,.44,.23]
   if n==24:sizes=[.32,.30,.38]
   a,b=[int(free*t) for t in sizes[:2]]
   if n==30:
    pics([0],a);copy(body[:1]);pics([1],b);copy(body[1:]);pics([2],free-a-b)
   else:
    pics([0],a);pics([1],b);copy(body[:1]);pics([2],free-a-b);copy(body[1:])
  elif n==3:
   copy(body[:1]);pics([0],376);pics([1],(free-376)//2);pics([2],free-376-(free-376)//2);copy(body[1:])
  elif n in (5,17):
   # Receipts lead. Keep the full master next and use the lower return for the closing image.
   h=412 if n==5 else 462
   pics([0],h)
   if n==5:
    pics([1],free-h-330);copy(body[:1]);pics([2],330);copy(body[1:])
   else:
    pics([1],(free-h)//2);copy(body);pics([2],free-h-(free-h)//2)
  elif n in (9,14,25):
   h=round(free*.32);pics([0],h);pics([1],h);copy(body[:1]);pics([2],free-2*h);copy(body[1:])
  elif n==16:
   h=round(free*.405);pics([0],h);copy(body[:1]);pics([1,2],free-h);copy(body[1:])
  elif n==27:
   pics([0,1],435);copy(body[:1]);pics([2],free-435);copy(body[1:])
  elif n==15:
   pics([0],260);copy(body[:1]);pics([1],free-660);copy(body[1:-1]);pics([2],400);copy(body[-1:])
  elif n==26:
   h=free//3;pics([0],h);copy(body[:1]);pics([1],h);copy(body[1:]);pics([2],free-2*h)
  elif n==4:
   pics([0],free//3);copy(body[:2]);pics([1],free//3);copy(body[2:4]);pics([2],free-2*(free//3));copy(body[4:])
  elif n in (10,19,20):
   a,b={10:(.25,.445),19:(.345,.31),20:(.39,.29)}[n]
   a,b=round(a*free),round(b*free)
   pics([0],a);pics([1],b);copy(body[:1]);pics([2],free-a-b);copy(body[1:])
  elif family=='Sequence' or (n in [4,15,28] and free>=938):
   lead=[.28,.43,.29] if n not in (7,10,20,28) else [.30,.28,.42]
   a,b=[int(free*x) for x in lead[:2]]
   pics([0],a);pics([1],b);copy(body[:1]);pics([2],free-a-b);copy(body[1:])
  else:
   a=int(free*(.64 if first else .36))
   pics([0] if first else [0,1],a)
   cut=0 if n==2 else 1 if family!='Evidence' else min(2,len(body))
   copy(body[:cut]);pics([1,2] if first else [2],free-a);copy(body[cut:])
 for j in range(reserve):
  rect(68,top+22,944,2,pal[2]);top+=56
 if n==2:top+=30
 assert top==1852
 out.append('</svg>')
 P('portrait/'+id+'.svg').write_text('\n'.join(out))
 metrics[id]=dict(family=family,position=n,time=p['time'],frames=zones,reserved_rows=reserve,swatches=pal,source_sha256=hashlib.sha256(raw.encode()).hexdigest())
 deck += ['## '+id,'',f"**P{n:03} · {p['title']} · {p['time']} · {family}** · [Portrait](portrait/{id}.svg) · [Shots]({p['board']})",'']
 for tag,cue in p['entertainment'].items():
  deck+=['**'+{'story':'Reader beat','business':'Physical business','set':'Set detail'}[tag]+'** · '+cue,'']
 if 'editorial_only' in p:
  deck+=['**Combat rehearsal**','']+['- '+q['beat_id']+' — '+q['combat_direction'] for q in p['shots']]+['']
 for title,val in [('Sunday rehearsal',p['sunday']),('Acting',v['perform']),('Physical sound cue',v['sound']),('Silent intent',v['silent']),('Page turn',v['turn']),('Lens sequence',l['lens']),('Key light',l['key']),('Bounce',l['bounce']),('Surface',l['texture']),('Wardrobe',c['wardrobe']),('Props',c['props']),('Position and contact',c['blocking']),('Witnesses',c['spectators'])]:
  deck+=['**'+title+'** · '+val,'']
P('DIRECTION.md').write_text('\n'.join(deck))
P('rehearsal.json').write_text(json.dumps(metrics,indent=2))
