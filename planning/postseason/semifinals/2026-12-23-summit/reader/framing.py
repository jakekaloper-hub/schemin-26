"""Editorial camera windows in upright 1020-unit drawing space. All preserve square pixels."""
import html
# Preserve A/B/C order and one uncropped geography master for every arena sequence.
windows={
 (4,2):(45,0,950,370),
 (5,2):(555,0,465,418),
 (6,0):(102,0,816,434),
 (7,1):(40,32,849,310),
 (8,0):(38,108,171,112),
 (9,1):(164,56,680,227),
 (10,1):(95,63,830,377),
 (11,1):(117,0,786,440),
 (12,0):(0,0,1020,440),
 (13,0):(141,4,738,436),
 (14,1):(254,42,512,398),
 (17,1):(251,28,517,370),
 (15,2):(93,32,833,338),
 (16,1):(274,0,472,359),
 (16,2):(274,0,472,359),
 (17,1):(109,0,802,440),
 (18,1):(104,0,812,330),
 (19,1):(79,36,862,312),
 (20,0):(79,93,454,332),
 (21,0):(510,16,427,304),
 (21,1):(110,0,800,440),
 (22,1):(84,0,878,440),
 (22,1):(96,0,924,440),
 (23,1):(146,0,689,297),
 (24,0):(98,0,824,440),
 (25,1):(223,60,574,380),
 (26,0):(137,54,688,340),
 (26,1):(126,57,696,338),
 (26,2):(86,46,842,356),
 (28,0):(210,0,447,370),
 (28,1):(489,0,500,370),
 (30,2):(218,113,584,220)}
def panel(n,i,frame,w,h,raw,cp,font):
 def label(x,y,t,z,c):
  return f'<text x="{x}" y="{y}" font-size="{z}" font-family="DejaVu Sans" fill="{c}">{html.escape(t)}</text>'
 gold='#f0c784';ivory='#faf7ec'
 if n==3 and i==0:
  data=f'<g data-layer="typeset-receipts"><rect width="{w}" height="{h}" fill="#0a141f"/>'
  for j,fact in enumerate(cp[4:]):
   y=47+122*j
   for l,team in enumerate(fact.split(' — ')):
    name,pts=team.rsplit(' ',1)
    color=gold if l==0 else ivory
    data+=label(68,y+l*48,name,39,color)+label(1012-font('DejaVu Sans',39).getlength(pts),y+l*48,pts,39,color)
   data+=f'<path d="M1022 {y-34}h34l-34 34Z" fill="#3f5a66"/>'
   if j<2:data+=f'<path d="M68 {y+68}h944" stroke="#445b69" stroke-width="2"/>'
  return raw+data+'</g>',f'0 0 {w} {h}'
 if i==0 and n in (5,17):
  facts=cp[{3:4,5:5,17:4}[n]:]
  z=40;f=font('DejaVu Sans',z)
  rows=[]
  for fact in facts:
   a,b=fact.split(' · ',1) if ' · ' in fact else ('',fact)
   if a:rows.append((a,gold,34))
   if f.getlength(b)>956:
    cut=' — ' if ' — ' in b else ' · '
    left,right=b.split(cut,1)
    rows.extend([(left,ivory,z),(cut.strip()+' '+right,ivory,z)])
   else:rows.append((b,ivory,z))
  assert h>=len(rows)*48
  y=int((h-len(rows)*48)/2)
  data=f'<g data-layer="typeset-receipts"><rect width="{w}" height="{h}" fill="#0a141f" fill-opacity=".97"/>'
  for t,c,z in rows:
   assert font('DejaVu Sans',z).getlength(t)<970,t
   data+=label(60,y+38,t,z,c)
   y+=48
  return raw+data+'</g>',f'0 0 {w} {h}'
 if n==27 and i<2:
  names=[q.text for q in frame.iter() if q.tag.endswith('}text') and q.text]
  assert len(names)==(5,3)[i]
  data=f'<g data-layer="known-exits"><rect width="{w}" height="{h}" fill="#101e2b"/>'
  data+=label(32,48,('REGULAR SEASON','QUARTERFINALS')[i],32,gold)
  for j,name in enumerate(names):
   y=round(24+h/2+(j-(len(names)-1)/2)*64)
   data+=f'<path d="M25 {y+26}H{w-25}" stroke="#476377" stroke-width="2"/>'+label(32,y+10,name,38,ivory)
  return raw+data+'</g>',f'0 0 {w} {h}'
 if n in (14,25) and i==2:
  for j,name in enumerate([q.text for q in frame.iter() if q.tag.endswith('}text') and q.text]):
   data=label(225,155+88*j,name,39,ivory)
   raw+=data
  return raw,'134 16 752 374'
 if n in (2,29) and i==2:
  for x,t in [(110,'CROWN STAIR'),(624,'GROVE OF STANDARDS')]:
   raw+=label(x,70,t,29,gold)
  raw+=label(375,414,'CHAMPIONSHIP',33,ivory)
 if n==29 and i<2:
  raw+=label(94 if i==0 else 614,132,('CROWN STAIR','GROVE')[i],41,ivory)
  return raw,('24 50 524 300' if i==0 else '472 50 524 300')
 if n==27 and i==2:
  raw+=label(210,124,'SEMIFINALS',37,gold)
 if n==26 and i<2:
  # Foreground coat shoulders carry the open and closed hands into the same protected rail.
  for x,y in ([(283,330),(667,330)] if i==0 else [(247,335),(662,327)]):
   raw+=f'<path d="M{x-61} 348 Q{x-36} {y-49} {x} {y-13} L{x+33} 348Z" fill="#334051" stroke="#8097a2" stroke-width="3"/>'
 if n==2 and i<2:
  for j,seed in enumerate(((1,4),(2,3))[i]):
   if seed!=1:
    raw+=f'<g data-layer="group-rate"><path d="M{85+j*470} 287h388m-388 13h388" stroke="#d9b57b" stroke-width="7"/></g>'
   raw+=label(218+j*470,374,'#'+str(seed),64,ivory)
 if n==26 and i==2:
  raw+='<path d="M114 72H487V147H114ZM525 72H902V147H525Z" fill="#c0b391"/>'
  raw+=label(151,126,'TOTAL',44,'#202d39')+label(566,126,'MARGIN',44,'#202d39')
 view=windows.get((n,i),(0,0,1020,370 if n in (4,15,28) else 440))
 return raw,' '.join(map(str,view))
