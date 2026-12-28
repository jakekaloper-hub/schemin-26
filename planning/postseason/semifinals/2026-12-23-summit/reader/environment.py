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
 silver='#d7ebf0'; amber='#e6bd82'; deep='#071522'
 if n==1:
  top=wash('C','M0 0H1080V550L0 750Z',silver,.35)
  base=wash('G','M0 757L1080 557V1270H0Z','#9ac4b2',.27,True)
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
   return after(raw,'<path d="M0 210L1020 160V416H0Z"[^>]*>',layer('window',field))
  dusk=n==28
  tint='#a6b9ea' if dusk else silver
  field=wash('S','M0 0H1020V370H0Z',tint,.32,dusk)
  field+=path('M0 182Q225 158 477 174T1020 149V192H0Z',tint,.13)
  for j in range(4):
   x=(730 if dusk else 45)+29*j
   field+=path(f'M{x} {181+8*j}l165 -3 -18 3 -121 2Z',tint,.49)
  field+=path('M0 259L1020 207V211L0 265Z',tint,.5)
  field+=path('M0 341L1020 283V370H0Z',deep,.24)
  return after(raw,'<path d="M0 260L1020 208V416H0Z"[^>]*>',layer('sea',field))
 if n==3 and i:
  for x in (31,546):
   raw=after(raw,f'<rect x="{x}" y="28" width="439"[^>]*>',layer('prep',wash('r'+str(x),f'M{x} 28h439v378h-439Z',silver,.24)))
  return raw
 if 'data-layer="set"' not in raw:
  # Restrict neutral optical falloff to the backing board, never the register or copy.
  field=wash('F','M0 0H1020V440H0Z','#8b9cc5' if n==30 else '#dbc69f',.14)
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
 return after(raw,'<rect x="0" y="264" width="1020" height="176"[^>]*>',layer('bounce',floor))
