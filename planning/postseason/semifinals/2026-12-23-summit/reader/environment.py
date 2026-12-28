"""Set-local value studies, never a result selection or a venue grant."""
import re

def apply(id,p,raw,i):
 n=p['slot']
 tag=f'e{n}_{i}'
 def path(d,c,a):
  return f'<path d="{d}" fill="{c}" opacity="{a}"/>'
 def layer(k,s):
  return f'<g data-layer="environment-{k}">{s}</g>'
 def wash(k,d,c,a,reverse=False):
  u=tag+k
  ends='x1="100%" x2="0%"' if reverse else 'x1="0%" x2="100%"'
  return (f'<defs><linearGradient id="{u}" {ends} y1="0%" y2="20%">'
          f'<stop stop-color="{c}" stop-opacity="{a}"/><stop offset=".65" stop-color="{c}" stop-opacity="0"/>'
          '<stop offset="1" stop-color="#041020" stop-opacity=".32"/></linearGradient></defs>'+path(d,'url(#'+u+')',1))
 def after(s,pattern,m):
  matches=list(re.finditer(pattern,s))
  assert matches,(id,i,pattern)
  t=matches[-1].end()
  return s[:t]+m+s[t:]
 def focus(k,x,y,rx,ry,center,core,edge,height=440,width=1020):
  # A photographic value study on the set only. No pixel blur or filter dependencies.
  u=tag+k
  return (f'<defs><radialGradient id="{u}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" gradientTransform="translate({x} {y}) scale({rx} {ry})">'
          f'<stop stop-color="{center}" stop-opacity="{core}"/><stop offset=".69" stop-color="{center}" stop-opacity="0"/>'
          f'<stop offset="1" stop-color="#071220" stop-opacity="{edge}"/></radialGradient></defs>'
          +path(f'M0 0H{width}V{height}H0Z','url(#'+u+')',1))
 def cast(x,y,w,drop=9):
  return path(f'M{x} {y}h{w}l{drop} {drop}h-{w}Z','#071220',.53)
 silver='#d7ebf0'; amber='#e6bd82'; deep='#071522'
 if n==1:
  top=wash('C','M0 0H1080V550L0 750Z',silver,.35)
  base=wash('G','M0 757L1080 557V1270H0Z','#9ac4b2',.27,True)
  # Keep the two background families separate even at the diagonal.
  top+=path('M0 440L1080 423V457L0 467Z',deep,.34)
  base+=path('M0 1170L1080 1132V1270H0Z',deep,.29)
  for j in range(6):
   x=j*180
   top+=path(f'M{x+12} 375V121q78 -167 156 0q-78 -150 -151 3v231Z',silver,.12 if j in (2,3) else .27)
   if j==4:base+=focus('pine',830,825,376,248,'#9dcfb3',.32,0,1270,1080)
   base+=path(f'M{x+12} 1100l19 -291 4 74 -17 217Z','#91b9a4',.28)
  for x in (235,845):
   for y in (549,1199):
    base+=f'<ellipse cx="{x}" cy="{y}" rx="151" ry="18" fill="{deep}" opacity=".48"/>'
  return after(raw,'<path d="M0 752L1080 552"[^>]*>',layer('detached',top+base))
 if n in (4,15,28):
  if n==15:
   field=wash('W','M0 0H1020V370H0Z',amber,.25)
   for x in range(0,1000,180):
    field+=path(f'M{x} 0h166v171h-166Z',silver,.09)
    field+=path(f'M{x} 171h166l120 199h-145Z',silver,.11)
   field+=path('M0 305L1020 251V370H0Z',amber,.08)
   # Four ticket shadows terminate at the register. Keep the paper face unmarked.
   if i==0:
    field+=focus('desk',475,190,570,290,amber,.12,.44,370)
    for j in range(4):
     x=478+j*103
     field+=path(f'M{x+92} 18l5 5v85h-5Z',deep,.56)
    field+=path('M525 365L970 311L981 323L546 370Z',deep,.6)
   elif i==1:
    field+=focus('counter',478,215,620,228,amber,.17,.33,370)
    field+=cast(331,250,305,16)
   else:
    field+=cast(108,361,804,9)+path('M912 44l13 17v309h-13Z',deep,.55)
   return after(raw,'<path d="M0 210L1020 160V416H0Z"[^>]*>',layer('window',field))
  dusk=n==28
  tint='#a6b9ea' if dusk else silver
  field=wash('S','M0 0H1020V370H0Z',tint,.32,dusk)
  field+=path('M0 182Q225 158 477 174T1020 149V192H0Z',tint,.13)
  for j in range(4):
   x=(730 if dusk else 45)+29*j
   field+=path(f'M{x} {181+8*j}l165 -3 -18 3 -121 2Z',tint,.49)
  field+=path('M0 259L1020 207V211L0 265Z',tint,.5)
  if dusk and i==2:
   # Cover the old lower sea band and plank seams. All eight rear marks at y=200/201
   # land on the same existing deck as both arrivals. Horizon remains above the row.
   field+=path('M0 185L1020 163V370H0Z','#233342',1)
   field+=path('M0 182L1020 160V164L0 186Z',tint,.46)
   for x in range(-150,1250,156):
    a=510+(x-510)*.6
    field+=path(f'M{a} 186L{x} 370h3Z','#78909d',.48)
   field+=wash('return','M0 185L1020 163V370H0Z',tint,.19,True)
  elif i==2 and not dusk:
   # Two unobstructed widths behind the measuring cord. No premature arrivals.
   for x in (712,835):
    field+=path(f'M{x} 283l83 -4 -7 62 -79 5Z',silver,.075)
  field+=path('M0 341L1020 283V370H0Z',deep,.24)
  field+=focus('terrace',496,220,632,273,tint,.07,.29,370)
  return after(raw,'<path d="M0 260L1020 208V416H0Z"[^>]*>',layer('sea',field))
 if n==3 and i:
  for x in (31,546):
   raw=after(raw,f'<rect x="{x}" y="28" width="439"[^>]*>',layer('prep',wash('r'+str(x),f'M{x} 28h439v378h-439Z',silver,.24)))
  # Oblique joint light stays within each prep panel and beneath the equipment.
  for x in (31,546):
   raw=after(raw,f'<rect x="{x}" y="28" width="439"[^>]*>',path(f'M{x} 28h134l281 378h-87Z',silver,.12))
  return raw
 if 'data-layer="set"' not in raw:
  # Restrict neutral optical falloff to the backing board, never the register or copy.
  field=wash('F','M0 0H1020V440H0Z','#8b9cc5' if n==30 else '#dbc69f',.14)
  if n==29:
   # Equal mirror values for each finalist. The convergence is a graphic only.
   field=focus('rail',(245,775,510)[i],(156,156,340)[i],510,248,amber,.15,.42)
  if n==27:
   field=focus('roll',510,220,480,(310,205,145)[i],silver,.14,.31)
  if n==30 and i==1:field+=focus('gates',510,244,561,269,'#9bb2cf',.29,.42)
  if n==30 and i==2:field=focus('close',510,205,486,219,'#8799ae',.09,.57)
  if n==30 and i<2:field+=path('M0 201Q510 166 1020 201V214H0Z',silver,.11)
  return after(raw,'<rect x="0" y="0" width="1020" height="440"[^>]*>',layer('paper',field))
 grove='#183338' in raw
 tint=('#a5b7df' if n==26 else '#b3cece' if grove else silver)
 amount=.14 if 18<=n<=21 else .29 if 11<=n<=14 else .22
 air=wash('K','M0 0H1020V264H0Z',tint,amount)
 floor=wash('B','M0 264H1020V440H0Z','#99ae84' if grove else '#bfcbd7',.2)
 if grove:
  # Canopy gaps break on the floor at the same world x, before camera transforms.
  for x,w in ((-245,50),(-109,24),(184,61),(523,32),(577,14)):
   air+=path(f'M{x} 0h{w}l303 264h-{w+32}Z',tint,amount*.52)
   a=x+271
   floor+=path(f'M{a} 264h{w+32}l452 176h-{w+77}Z',tint,amount*.69)
  for x in (15,205,345,649,906):
   floor+=path(f'M{x} 264l250 92 -66 -12 -219 -80Z',deep,.26)
 else:
  for x in range(-60,1050,150):
   air+=path(f'M{x+125} 213V115q-50 -131 -100 0q50 -142 105 -1v99Z',tint,.45)
   air+=path(f'M{x} 213h150v3h-150Z',tint,.34)
   floor+=path(f'M{x} 264h41l261 176h-79Z',deep,.28)
  for y in (287,317,369,435):
   floor+=path(f'M0 {y-3}h431l-38 3H0Z',silver,.23)
 anchor='<g data-layer="sky-and-mist"'
 assert anchor in raw,(id,i)
 raw=raw.replace(anchor,layer('key',air)+anchor,1)
 # Isolate action from repeated arches and branching silhouettes. The optical
 # mask rides inside the existing camera transform and behind all cast and gear.
 scale=p['shots'][i].get('shot_scale','')
 close='tight' in scale or 'close' in scale or (n,i) in {(7,1),(10,1),(20,0),(21,0)}
 low='low' in scale or 'ground' in scale
 y=283 if low else 177 if close else 207
 if n in (14,25) and i==1:y=286
 if n==5 and i==1:cx=584
 elif n==20 and i==0:cx=348
 else:cx=510
 # A cooler, flatter backing reduces competition with the foreground silhouettes.
 quiet='#112034' if not grove else '#7e9c9b'
 opacity=.54 if close else .29 if 'medium' in scale else .13
 if grove:opacity=round(opacity*.73,3)
 aperture=focus('depth',cx,y,494 if close else 652,266 if close else 330,quiet,opacity,.47 if close else .28)
 if n in (14,25) and i==2:
  aperture+=cast(196,300,628,10)
 if n in (7,10,19,20,23) and i==1:
  # Low shallow diagonal bounce on the near surface, never a strike effect.
  aperture+=path('M39 415L814 399L637 412Z',silver,.25)
 # The outer set group ends before the props, fighters or witness foreground.
 start=raw.index('<g data-layer="set"')
 level=0
 for m in re.finditer(r'<(/?)g(?: |>)[^<]*',raw[start:]):
  level+=-1 if m.group(1) else 1
  if level==0:
   end=start+m.start()
   raw=raw[:end]+layer('depth',aperture)+raw[end:]
   break
 else:raise AssertionError((id,i,'unclosed set'))
 return after(raw,'<rect x="0" y="264" width="1020" height="176"[^>]*>',layer('bounce',floor))
