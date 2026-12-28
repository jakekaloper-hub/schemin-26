"""Editorial camera windows in upright 1020-unit drawing space. All preserve square pixels."""
import html
# Preserve A/B/C order and one uncropped geography master for every arena sequence.
windows={
 (4,2):(45,0,950,370),
 (5,2):(555,0,465,418),
 (6,0):(527,70,360,208),
 (7,1):(160,32,704,277),
 (8,0):(38,108,171,112),
 (9,1):(164,56,680,227),
 (10,1):(95,63,830,377),
 (11,1):(138,30,744,293),
 (12,0):(0,0,1020,440),
 (13,0):(141,4,738,436),
 (14,1):(254,42,512,398),
 (15,2):(93,32,833,338),
 (16,1):(274,0,472,359),
 (16,2):(274,0,472,359),
 (17,1):(109,0,802,440),
 (18,1):(104,0,812,330),
 (19,1):(79,36,862,312),
 (20,0):(79,93,454,332),
 (21,0):(510,16,427,304),
 (22,1):(96,0,924,440),
 (23,1):(146,0,689,297),
 (24,0):(229,0,528,302),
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
 if i==0 and n in (3,5,17):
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
  for j,name in enumerate(names):
   y=round(h/2+(j-(len(names)-1)/2)*64)
   data+=f'<path d="M25 {y+26}H{w-25}" stroke="#476377" stroke-width="2"/>'+label(32,y+10,name,38,ivory)
  return raw+data+'</g>',f'0 0 {w} {h}'
 if n in (14,25) and i==2:
  for j,name in enumerate([q.text for q in frame.iter() if q.tag.endswith('}text') and q.text]):
   data=label(225,155+88*j,name,39,ivory)
   raw+=data
  return raw,'134 16 752 374'
 if n==26 and i<2:
  # Foreground coat shoulders carry the open and closed hands into the same protected rail.
  for x,y in ([(283,330),(667,330)] if i==0 else [(247,335),(662,327)]):
   raw+=f'<path d="M{x-61} 348 Q{x-36} {y-49} {x} {y-13} L{x+33} 348Z" fill="#334051" stroke="#8097a2" stroke-width="3"/>'
 if n==2 and i<2:
  for j,seed in enumerate(((1,4),(2,3))[i]):
   raw+=label(225+j*470,366,'#'+str(seed),46,ivory)
 if n==26 and i==2:
  raw+='<path d="M114 72H487V147H114ZM525 72H902V147H525Z" fill="#c0b391"/>'
  raw+=label(151,126,'TOTAL',44,'#202d39')+label(566,126,'MARGIN',44,'#202d39')
 view=windows.get((n,i),(0,0,1020,370 if n in (4,15,28) else 440))
 return raw,' '.join(map(str,view))
