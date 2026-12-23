import json, pathlib, math, html, subprocess, hashlib
from PIL import ImageFont
ROOT=pathlib.Path(__file__).parent
D=json.loads((ROOT/'input.json').read_text())
FONTS={n:subprocess.check_output(['fc-match','-f','%{file}',f],text=True) for n,f in [('body','Merriweather'),('title','Playfair Display'),('fact','DejaVu Sans')]}
FONT={'body':44,'title':59,'fact':36,'header':32,'note':26}
LEAD={'body':56,'title':69,'fact':46,'header':40,'note':32}
FAM={'body':'Merriweather','title':'Playfair Display','fact':'DejaVu Sans','header':'DejaVu Sans','note':'DejaVu Sans'}
E=html.escape
def wrap(text,typ,w):
 f=ImageFont.truetype(FONTS[typ if typ in FONTS else 'fact'],FONT[typ]); lines=[]; line=''
 for word in text.split():
  n=(line+' '+word).strip()
  if line and f.getlength(n)>w:lines.append(line);line=word
  else:line=n
 if line:lines.append(line)
 assert all(f.getlength(l)<=w+0.01 for l in lines)
 return lines
def block(strings,typ,w,gap=10):
 return sum(len(wrap(s,typ,w))*LEAD[typ]+gap for s in strings)
def rect(x,y,w,h,fill,stroke='none',sw=0,rx=0):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" rx="{rx}"/>'
def line(x,y,x2,y2,color='#b9baab',sw=5):
 return f'<path d="M{x} {y}L{x2} {y2}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"/>'
def text(x,y,s,typ,fill='#f3ead6'):
 return f'<text x="{x}" y="{y}" font-family="{FAM[typ]}" font-size="{FONT[typ]}" fill="{fill}">{E(s)}</text>'
def drawblock(parts,strings,x,y,typ,w,gap=10):
 start=y
 for s in strings:
  for l in wrap(s,typ,w):
   parts.append(text(x,y+FONT[typ],l,typ));y+=LEAD[typ]
  y+=gap
 return y-start
def figure(x,y,scale,kind,pose,side,tool='out',contact=None):
 # Local coordinates of an editable blocking mannequin; not likeness artwork.
 low=pose in ['knee','sit','rise']; lean=pose in ['lean','recoil','rise']
 h=120 if low else 170; tilt=-side*18 if pose=='brace' else side*18 if lean else 0
 col={'B':'#bebbaf','D':'#d9d1b6','H':'#b75b54','P':'#889d79'}.get(kind,'#b5b5b5')
 top=y-h*scale; mid=y-(h-60)*scale
 out=[f'<g data-character="{kind}" data-pose="{pose}">']
 out.append(line(x,mid,x+tilt*scale,top+24*scale,col,25*scale))
 for dd in [-1,1]:
  if low:out.append(line(x,mid,x+dd*28*scale,y-17*scale,col,12*scale));out.append(line(x+dd*28*scale,y-17*scale,x+dd*45*scale,y,col,10*scale))
  else:out.append(line(x,mid,x+dd*25*scale,y,col,12*scale))
 heads=[-36,0,36] if kind=='P' else [0]
 for dx in heads:
  cx=x+(tilt+dx)*scale;cy=top-(10 if dx==0 else 0)*scale
  if kind=='P':out.append(line(x+tilt*scale,top+24*scale,cx,cy,col,7*scale))
  out.append(f'<circle cx="{cx}" cy="{cy}" r="{17*scale}" fill="{col}" stroke="#171b20" stroke-width="{2*scale}"/>')
 if kind=='D':out.append(line(x+(tilt-24)*scale,top-6*scale,x+(tilt+24)*scale,top-6*scale,'#f3ead6',7*scale))
 if kind=='B':out.append(f'<path d="M{x-20*scale} {top+30*scale}L{x} {top-30*scale}L{x+20*scale} {top+30*scale}Z" fill="#343a47" stroke="{col}" stroke-width="{2*scale}"/>')
 if kind=='H':out.append(line(x-28*scale,mid+5*scale,x+28*scale,mid+5*scale,'#d8ad70',9*scale))
 # separate hands and tool. Contacts guided to common endpoint only for weapon-contact diagrams.
 hx=x+side*34*scale;hy=mid-16*scale;out.append(line(x+tilt*scale,top+36*scale,hx,hy,col,10*scale));out.append(line(x,top+46*scale,x-side*30*scale,mid+4*scale,col,9*scale))
 if tool=='rest':a,b=x+side*30*scale,y-3*scale;c,d=x+side*90*scale,y-3*scale
 elif contact:a,b=hx,hy;c,d=contact
 elif tool=='marker':a,b=hx,hy;c,d=hx,top-36*scale
 else:a,b=hx,hy;c,d=hx-side*50*scale,top-5*scale
 out.append(line(a,b,c,d,'#dfbb72',5*scale))
 if kind=='P' and tool!='marker':out.append(line(c-7*scale,d,c+7*scale,d,'#dfbb72',4*scale));out.append(line(c,d,c,d-13*scale,'#dfbb72',3*scale))
 if kind in ('D','H') and tool!='marker':out.append(line(c-9*scale,d,c+9*scale,d,'#dfbb72',7*scale))
 if tool=='marker':out.append(f'<path d="M{c} {d}l{36*scale} {9*scale}l{-36*scale} {22*scale}Z" fill="#bba65f"/>')
 out.append('</g>');return ''.join(out)
# Per-beat blocking; l/r stage positions as fraction of panel; special roles below.
P={
5:[(.28,.72,'lean','stand','approach'),(.36,.64,'lean','lean','weapon'),(.24,.76,'recoil','recoil','out')],
6:[(.43,.57,'lean','lean','body'),(.39,.61,'recoil','lean','armor'),(.27,.73,'recoil','stand','out')],
7:[(.26,.74,'stand','stand','route'),(.43,.57,'lean','lean','body'),(.25,.75,'recoil','recoil','out')],
8:[(.26,.74,'stand','lean','approach'),(.36,.64,'lean','lean','weapon'),(.25,.73,'recoil','stand','out')],
9:[(.43,.57,'lean','lean','body'),(.24,.76,'knee','knee','out'),(.26,.74,'rise','rise','out')],
10:[(.25,.75,'stand','stand','route'),(.36,.64,'lean','lean','weapon'),(.26,.74,'stand','stand','out')],
11:[(.27,.73,'stand','stand','grip'),(.43,.57,'lean','lean','body'),(.25,.75,'stand','stand','out')],
16:[(.25,.75,'stand','stand','approach'),(.36,.64,'lean','lean','weapon'),(.23,.77,'recoil','recoil','out')],
17:[(.25,.75,'stand','stand','out'),(.43,.57,'recoil','lean','body'),(.26,.75,'knee','stand','out')],
18:[(.25,.75,'rise','stand','out'),(.43,.57,'lean','recoil','body'),(.25,.76,'stand','recoil','out')],
19:[(.25,.75,'stand','stand','approach'),(.36,.64,'lean','lean','weapon'),(.24,.76,'knee','stand','out')],
20:[(.25,.75,'stand','stand','route'),(.36,.64,'lean','lean','weapon'),(.43,.57,'brace','brace','body')],
21:[(.25,.75,'stand','stand','out'),(.36,.64,'lean','lean','weapon'),(.25,.75,'stand','stand','out')]
}
def scene(p,j,y,h,parts):
 s=p['shots'][j]; n=p['slot']; grove=14<=n<=23; crown=4<=n<=13
 bg='#16272a' if grove else '#222b38'
 if s['role'] in ['public editorial','detached editorial','public','detached impression'] or not s['z']:bg='#28323a'
 parts.append(f'<g id="{s["id"]}" data-contact="{str(s["contact"]).lower()}"><title>{E(s["dir"])}</title>')
 parts.append(rect(24,y,1032,h,bg,'#74817e',2,6))
 # Geometric horizon and specific landmarks; no new canon asserted.
 base=y+h*.79
 if grove:
  for x in [65,160,920,1015]:parts.append(line(x,y+18,x+10,base,'#415a4c',16))
  parts.append(line(52,base,1028,base,'#65786b',3))
 elif crown:
  for x in [88,230,850,992]:parts.append(line(x,y+20,x,base,'#485765',12))
  parts.append(line(50,base,1030,base,'#78838c',3))
 else:parts.append(line(48,base,1032,base,'#586772',3))
 sc=max(.29,min(1.45,(base-y-56)/210))
 role=s['role']
 if n==1:
  for k,x in zip(['B','D','H','P'],[220,410,670,860]):parts.append(figure(x,base,sc,k,'stand',1 if x<540 else -1))
 elif n in P or n in (12,22):
  pat=P.get(n)
  if n in (12,22):
   win=p['w'] in [8,3]
   pat=([(.28,.72,'lean','stand','approach'),(.36,.64,'lean','lean','weapon'),(.25,.75,'stand' if win else 'sit','sit' if win else 'stand','finish')] if n==12 else [(.43,.57,'lean','lean','body'),(.27,.73,'stand' if win else 'sit','sit' if win else 'stand','out'),(.25,.75,'stand' if win else 'sit','sit' if win else 'stand','finish')])
  l,r,lp,rp,mode=pat[j]
  # center tool collision, body check has tool endpoints out; smaller size on wide.
  if 'wide' in s['scale']:sc*=.77
  elif 'tight' in s['scale'] or 'close' in s['scale']:sc=min(sc*1.1,(base-y-56)/210)
  if mode=='body':sc=min(sc,1.1);l,r=.5-.046*sc,.5+.046*sc;lp=rp='brace'
  x1=24+1032*l;x2=24+1032*r; pair=('H','P') if grove else ('B','D')
  cp=(540,base-105*sc) if mode=='weapon' else None
  lefttool='out';righttool='out'
  if n==11 and j==0:
   parts.append(line(200,y+h*.65,480,y+h*.42,'#dfbb72',12));parts.append(line(880,y+h*.65,600,y+h*.42,'#dfbb72',12));parts.append(rect(322,y+h*.47,75,48,'#c0b9a0','#1b2028',3,12));parts.append(rect(680,y+h*.47,75,48,'#d4ccb1','#1b2028',3,12));lefttool=righttool='out'
  if mode=='finish':
   if p['w'] in [8,3]:righttool='rest';lefttool='marker' if n==22 else 'out'
   else:lefttool='rest';righttool='marker' if n==22 else 'out'
  if n==22 and j==1:lefttool=righttool='rest'
  if not (n==11 and j==0):
   parts.append(figure(x1,base,sc,pair[0],lp,1,lefttool,cp));parts.append(figure(x2,base,sc,pair[1],rp,-1,righttool,(x1+12*sc,base-113*sc) if mode=='armor' else cp))
  if mode=='route':parts.extend([line(x1-55,base+6,x1+55,base+6,'#8ea89f',3),line(x2-55,base+6,x2+55,base+6,'#8ea89f',3)])
 elif n in [13,23] and j<2:
  win=p['w'] in [8,3];pair=('H','P') if grove else ('B','D')
  if j==0:
   parts.append(figure(280,base,sc,pair[0],'stand' if win else 'sit',1,'out' if win else 'rest'));parts.append(figure(800,base,sc,pair[1],'sit' if win else 'stand',-1,'rest' if win else 'out'))
  else:parts.append(figure(540,base,min(sc*1.35,(base-y-56)/170),pair[1] if win else pair[0],'sit',-1 if win else 1,'rest'))
 elif (n==4 and j in [1,2]) or (n==14 and j==0) or (n==15 and j in [1,2]):
  pair=('H','P') if grove else ('B','D');parts.append(figure(320,base,sc,pair[0],'stand',1));parts.append(figure(760,base,sc,pair[1],'stand',-1))
 elif n==14 and j in [1,2]:parts.append(figure(540,base,sc,'H' if j==1 else 'P','stand',1))
 elif n==3 and j in [1,2]:
  pair=('B','D') if j==1 else ('H','P');parts.append(line(540,y+15,540,base,'#65746f',3))
  parts.append(figure(320,base,sc,pair[0],'stand',1));parts.append(figure(760,base,sc,pair[1],'stand',-1))
 elif n==2 and j==2:
  parts.append(line(220,y+h*.48,480,y+h*.48,'#b3a783',4));parts.append(line(860,y+h*.48,600,y+h*.48,'#b3a783',4));parts.append(rect(480,y+h*.34,120,h*.3,'#35434b','#b3a783',3));
 elif n==25:
  count=[5,3,2][j]; rh=(h-66)/count;
  for k in range(count):parts.append(rect(94,y+50+k*rh,892,max(10,rh-6),'#35434b','#b3a783',2,3))
 elif n==27:
  if j==0:
   parts.append(line(150,y+h*.58,500,y+h*.58,'#b3a783',4));parts.append(line(930,y+h*.58,580,y+h*.58,'#b3a783',4))
  elif j==1:
   for x in [230,700]:parts.append(f'<path d="M{x} {base}V{y+h*.45}Q{x+75} {y+h*.17} {x+150} {y+h*.45}V{base}" fill="none" stroke="#b3a783" stroke-width="8"/>')
  else:parts.append(line(260,y+h*.6,820,y+h*.6,'#b3a783',3))
 elif n in (13,23) and j==2:
  names=['His Majesty’s Blood','Dr. Duckhook'] if n==13 else ['Slob on my Dobb','Three Dreaded Snake']
  rh=max(46,(h-112)/2);
  for k,nm in enumerate(names):
   ry=y+106+k*rh;parts.append(rect(65,ry,950,rh-7,'#35434b','#b3a783',3,5));parts.append(text(88,ry+40,nm,'fact'));parts.append(rect(830,ry+7,155,rh-20,'#1b252c','#88958e',2,3))
 elif n in (26,):
  for k in range(2):parts.append(rect(180+k*375,y+h*.24,345,h*.42,'#35434b','#b3a783',3,5))
  if n==26:parts.append(line(520,y+h*.45,560,y+h*.45,'#b3a783',4))
 elif n==24 and j in (0,1):
  for x in range(160,950,145):parts.append(figure(x,base,min(.6,sc),'','stand',1))
 # Technical note as distinct editable layer; not final visible copy.
 notes=s['id']+' · '+s['scale']+' · '+('CONTACT' if s['contact'] else 'NONCONTACT')
 parts.append(f'<g data-previs-annotation="not-reader-copy">{rect(35,y+8,1010,39,"#11171d")}'+text(48,y+36,notes,'note','#c1c9c7')+'</g>')
 parts.append('</g>')
receipts=[]
for p in D:
 n=p['slot']; parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">',f'<title>{E(p["id"]+" schematic — NOT RENDER AUTHORIZATION")}</title>',rect(0,0,1080,1920,'#10171e')];r={'id':p['id'],'source_shots':[s['id'] for s in p['shots']],'boxes':[],'text_metrics':[],'render_authorized':False}
 parts.append(text(68,65,"ROUND 2 PLAYOFFS",'header')); yy=82+drawblock(parts,[p['title']],68,82,'title',944,0)+12
 if n==1:
  scene(p,0,yy,1320,parts);r['boxes'].append([24,yy,1032,1320]);y=yy+1340
  k=drawblock(parts,p['data']+p['body'],68,y,'body',944);r['text_metrics'].append({'region':'deck','required':k,'reserved':1920-y-36});assert y+k<1888
 else:
  # Facts assigned to earlier ledger panels (rather than duplicating copy); P008/014 data after body.
  byshot={};footer=[]
  if n==2:byshot={0:p['data'][:3],1:p['data'][3:]}
  elif n in [3,4,15]:byshot={0:p['data']}
  elif n in [13,23]:byshot={2:p['data']}
  else:footer=p['data']
  bh=block(p['body'],'body',944,10);fh=block(footer,'fact',944,6)
  body_y=1884-bh-fh
  avail=body_y-yy-26
  mins=[max(176,block(byshot.get(i,[]),'fact',930,6)+80) for i in range(3)]
  if n in [13,23]:mins[2]=max(mins[2],250)
  assert avail>=sum(mins),(p['id'],avail,mins,bh,fh)
  slack=avail-sum(mins);weights=[1.0,1.3,1.0] if n in [5,6,7,8,9,10,11,12,16,17,18,19,20,21,22] else [1.05,1.0,1.05]
  hh=[int(mins[i]+slack*weights[i]/sum(weights)) for i in range(3)];y=yy
  for i,h in enumerate(hh):
   scene(p,i,y,h,parts);r['boxes'].append([24,y,1032,h])
   if byshot.get(i):
    facts=byshot[i];req=block(facts,'fact',930,6);parts.append(rect(56,y+47,968,req+12,'#10171e','#8f947f',1,3))
    used=drawblock(parts,facts,71,y+51,'fact',930,6);r['text_metrics'].append({'region':f'panel{i+1}_data','required':used,'reserved':h-60})
    assert used<=h-60
   y+=h+9
  assert y<=body_y+3,(p['id'],y,body_y)
  used=drawblock(parts,p['body'],68,body_y,'body',944,10);r['text_metrics'].append({'region':'body','required':used,'reserved':bh});fy=body_y+used
  if footer:
   used=drawblock(parts,footer,68,fy,'fact',944,6);r['text_metrics'].append({'region':'footer_facts','required':used,'reserved':fh})
  assert fy+fh<=1884
 parts.append('</svg>'); src=''.join(parts);path=ROOT/'drawings'/(p['id']+'.svg');path.write_text(src)
 r.update({'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'source':'drawings/'+path.name,'font_size_master_px':FONT,'phone_equivalent_body_px':FONT['body']*390/1080,'phone_equivalent_fact_px':FONT['fact']*390/1080,'schematic_copyfit':'PASS_METRIC_ONLY','condition':p['condition'],'render_authorized':False})
 receipts.append(r)
(ROOT/'drawing_metrics.json').write_text(json.dumps(receipts,indent=2)+'\n')
print('built',len(receipts),'treatments',sum(len(r['source_shots']) for r in receipts),'shots')
