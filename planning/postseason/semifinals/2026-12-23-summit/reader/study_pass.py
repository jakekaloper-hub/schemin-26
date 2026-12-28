"""Editable development boards. Run from reader with Python 3."""
import json,math,html,textwrap,random,hashlib,pathlib
P=pathlib.Path
D=json.load(open('../R2_APPROVED_27_FOLIO_CONTRACT.json'))
S=json.load(open('../VENUE_CONTEST_GATES.json'))
pins=json.load(open('../studies/predecessors.json'))
ink='#101b25'; bone='#eee4cc'; gold='#e8bb70'; slate='#638095'; ice='#b8d5d6'
def a(s):out.append(s)
def group(n,t=''):a(f'<g data-layer="{n}" transform="{t}">')
def end():a('</g>')
def path(d,f='none',s='none',w=2):a(f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}"/>')
def line(x,y,X,Y,c,w=2):path(f'M{x} {y}L{X} {Y}','none',c,w)
def box(x,y,w,h,c):a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
def dot(x,y,r,c):a(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
def txt(x,y,s,z=24,c=bone,ser=False):
 if s:a(f'<text x="{x}" y="{y}" font-family="DejaVu {"Serif" if ser else "Sans"}" font-size="{z}" fill="{c}">{html.escape(str(s))}</text>')
def wrap(y,s,z=21,c=bone):
 for row in textwrap.wrap(s,39 if z>20 else 43):
  txt(1060,y,row,z,c);y+=z+7
 return y
def segment(start,stop,c,e,w,distal=False):
 x,y=start;X,Y=stop
 group('distal' if distal else 'proximal',f'translate({x} {y}) rotate({math.degrees(math.atan2(y-Y,x-X))+90}) scale({w/20} {max(1,math.hypot(X-x,Y-y))/60})')
 if distal:
  path('M-9 0Q-8 -9 3 -8Q17 -5 11 24L6 53Q8 66 0 65Q-7 65 -6 57L-11 23Z',c,ink,2)
  path('M-7 4Q-9 15 -3 31L-3 48M7 7L5 20','none',e,1.5)
 else:
  path('M-11 4Q-8 -16 8 -9Q17 -3 12 28L8 59Q4 69 -8 60L-14 24Z',c,ink,2)
  path('M-9 3Q-12 25 -4 39L-5 53M7 0Q10 16 6 22','none',e,1.6)
 end()
def palm(x,y,kind,c,angle=0):
 group('hand-'+kind,f'translate({x} {y}) rotate({angle})')
 if kind=='plant':
  path('M-9 -8Q-4 -12 5 -7L10 1L19 6L16 9H-19L-16 4L-9 1Z',c,ink,1.8)
  for t in [-12,-5,2,9]:line(t,4,t-3,9,ink,1.4)
 elif kind=='open':
  path('M-8 -9L4 -9L11 1L18 6Q18 11 8 7L8 18L2 23L-7 18L-10 3Z',c,ink,2)
  for t in [-3,2]:line(t,6,t+1,19,ink,1.4)
 else:
  path('M-11 -6L-4 -12L8 -10Q15 -8 10 7L4 12L-9 8Z',c,ink,2)
  for t in [-6,-1,4]:path(f'M0 {t}q5 -1 11 1','none',ink,1.6)
  path('M-8 -4Q-8 -12 3 -9L6 -1Q3 4 -1 -1L-5 1',c,ink,1.8)
 end()
def flag(x,y):
 line(x,y,x,y-212,gold,6);path(f'M{x} {y-210}q53 -17 101 5l-19 36 16 29q-44 -22 -98 -6Z','#8b3942',gold);dot(x,y-214,7,gold)
def world(g,b,stage=0):
 group('set')
 phase=p['season_direction']['phase']
 glow=['#c7d8d8','#eac494','#c6ad72','#9db3bf','#8591b4'][phase]
 box(0,0,1020,440,'#183338' if g else '#213043')
 dot(760,80,105,'#2a4449' if g else '#304158')
 if g:
  for i in range(18):
   x=i*62-10;path(f'M{x} 292l{r.randint(-30,30)} -300h{r.randint(9,27)}l12 300Z','#10292d')
   path(f'M{x+8} 122l-72 -101m72 75l50 -60','none','#10292d',9)
  for x in [84,924]:
   path(f'M{x-34} 293L{x-10} 0h40l5 293Z','#102024');path(f'M{x} 48h{-1 if x>500 else 1}0v117l-21 21 -18 -21V48Z','#754149',gold)
 else:
  for x in range(-60,1050,150):
   path(f'M{x} 256V0h150v256h-25V115q-50 -131 -100 0v141Z','#142334',slate)
   box(x,213,150,30,'#3b5060')
  if stage: path('M357 240V91L510 5 663 91V240H630V103L510 42 390 103V240Z','#293e53',gold)
 group('sky-and-mist')
 a(f'<path d="M0 0H610L150 264H0Z" fill="{glow}" opacity=".10"/>')
 for row in range(3+phase):
  a(f'<path d="M0 {125+row*16}q280 -20 520 0t500 0" stroke="{glow}" opacity=".07" stroke-width="19" fill="none"/>')
 end()
 if g:
  for side in (1,-1):
   group('edge-bark',f'translate({0 if side==1 else 1020} 0) scale({side} 1)')
   path('M0 0H44L22 160L15 257H0Z','#0e2023')
   for j in range(5):path(f'M{8+j*6} 0l-8 89 3 26 -11 55','none','#3e5047',1.5)
   end()
 for i in range(9):path(f'M0 {112+i*14}q250 -18 460 0t560 0','none','#bfd9d3',.4)
 group('protected-gallery')
 for x in list(range(6,240,24))+list(range(798,1020,24)):
  y=223-r.randint(0,21);path(f'M{x-14} 250L{x} {y-13}l16 {263-y}Z',r.choice(['#435561','#182531','#3d4956','#60404a']));dot(x,y,7,ink)
 if n in (5,7,8,11,16,17,20,21,22,23):
  group('witness-reaction')
  for j in range(3):
   x=50+j*56;dx=([4,19,13] if n not in [11,21] else [0,-5,0])[ord(s["beat_id"][-1])-65]
   y=187-j%2*10
   path(f'M{x-20} 235L{x+dx-11} {y}l21 0L{x+23} 235Z',['#854650','#516a78','#414758'][j])
   dot(x+dx,y,12,ink);line(x+dx-9,y-8,x+dx+10,y-8,ice,4)
   line(x+dx-10,y+10,x+dx+13,y+15,gold,4)
   if n==7 and j==0:line(x,y+27,x+dx+48,y+5,'#854650',9)
   if n in (5,16,22) and i==1:line(x+15,y+30,x+dx+22,y-9,ice,5)
  end()
 for x in [0,770]:box(x,235,250,28,'#11232b');line(x,235,x+250,235,slate,4)
 end()
 box(0,264,1020,176,'#354a4b' if g else '#374756')
 a(f'<path d="M0 264H490L720 440H0Z" fill="{glow}" opacity=".10"/>')
 if g:
  for j in range(78):
   x=r.randrange(0,1020);y=r.randrange(269,438)
   path(f'M{x} {y}l8 -3 8 3 -9 2Z',r.choice(['#273939','#5a6046','#58654d','#897047']))
  for j in range(5):
   path(f'M0 {289+j*30}q54 -8 115 6t79 5M1020 {294+j*30}q-70 -13 -114 6','none','#26393b',4)
 else:
  for x in range(-600,1800,190):line(510+(x-510)*.21,264,x,440,'#52656a')
  for y in [270,287,317,369,435]:line(0,y,1020,y,'#52656a')
 if 4<=n<=13 and not g or 14<=n<=23 and g:
  group('winter-trim')
  for x in (38,935):
   if g:
    path(f'M{x} 34q19 20 43 0l-12 18 -12 -6 -17 6Z','#b9b7a0')
   else:
    path(f'M{x} 76q30 29 65 0','none','#35564c',13)
    for dx in (17,33,49):dot(x+dx,89,4,'#af4940')
   line(x+31,93,x+31,102,gold,2)
  end()
 if b:
  for k in range(7):
   y=267+k*24;box(0,y,1020,9,'#192837');line(0,y,1020,y,slate)
  path('M497 265L461 440H559L523 265Z',ink)
 end()
def tool(k,x,y,X,Y,sz=1):
 group('prop-'+k,f'translate({x} {y}) rotate({math.degrees(math.atan2(Y-y,X-x))+90}) scale({sz})')
 l=math.hypot(X-x,Y-y)/sz
 line(0,23,0,-l,gold if k in 'SP' else ice,7)
 if k=='B':
  path(f'M-9 -16L0 {-l} 9 -16Z',ice,bone);line(-21,-16,21,-16,gold,7);dot(0,23,6,gold)
 if k=='D':path(f'M-8 {-l}h35v13h-25l-10 -6Z',ink,bone,4)
 if k=='S':path(f'M-7 {-l+23}Q-28 {-l+19} -26 {-l}h52q2 19 -19 23Z',gold,ink);line(-29,-l,29,-l,gold,6);line(-20,-l,20,-l,ink,3);dot(0,-l+14,5,'#aa2c32')
 if k=='P':
  for dx in [-19,0,19]:
   ext=10 if dx==0 else 0
   path(f'M0 {-l+36}L{dx} {-l+26}v{-25-ext}','none',gold,5);path(f'M{dx-5} {-l+9-ext}l5 -16 5 16Z','#87d5ac')
 end()
def head(k,pose):
 if k=='P':
  for j in [-1,1,0]:
   # Keep neck roots fixed even as the three eye lines change.
   pitch={'opener':(-8,2,-34),'heckle':(8,14,52),'scan':(-46,-43,-40),'track':(-31,0,38),'watch':(-24,-19,-16),'pole':(4,8,13)}.get(pose,(-12,1,13))[j+1]
   drop=({-1:6,0:-23,1:9} if pose=='track' else {-1:1,0:-23,1:1} if pose in ('scan','heckle') else {-1:23,0:0,1:23})[j]
   group('serpent',f'translate({j*45} {drop})')
   path(f'M{-j*35} {56-drop}Q-10 27 0 12','none',ink,23);path(f'M{-j*35} {56-drop}Q-10 27 0 12','none','#407866',16)
   group('gaze-'+str(j),f'rotate({pitch} 0 12)')
   path('M-19 -15L-2 -23L14 -9 24 1 18 15 3 12 -11 20 -17 7Z','#205347','#88b8a0');line(3,-6,13,-3,gold,4);line(6,6,22,7,ink,3);dot(9,-4,1.5,ink);path('M-13 -5L-7 1 -11 9M-6 23l6 3 5 -3','none','#8aac94',1.5);end();end()
 elif k=='B':
  path('M-36 35L-24 -16 -4 -33 18 -28 34 29 8 43Z',ink,slate,4);path('M-26 21L-14 -9 3 -22 21 -12M-23 24L1 38 20 29','none',slate,2);path('M-9 -4L1 -2M9 -2L18 -5','none','#ffcc56',4)
 else:
  path('M-21 -20H16L25 4 19 6 15 23H-9L-22 7Z','#c69775',ink)
  if k=='D':
   dot(0,2,24,'#eae8db');dot(13,6,3,ink);path('M-20 3q-5 7 8 15l-1 -5 9 6M11 3l6 1','none',slate,1.8)
   path('M10 11Q30 16 45 12Q50 27 12 24Z','#e99948',ink)
   if pose=='opener':
    group('first-word')
    path('M10 14L48 12Q48 16 35 19L16 27L11 24Z',ink)
    path('M11 24L41 18Q36 34 8 29Z','#ef922d',ink)
    end()
   if pose=='laugh':
    group('laugh');path('M8 12L46 10 20 32 8 22Z',ink);path('M7 20L33 33Q15 39 7 20Z','#f39736');path('M7 8q6 -8 12 -1','none',ink,3);end()
   path('M-31 0L-22 -24H18L25 -8 38 3 -15 6Z',bone,ink);line(-24,-6,25,-6,slate,4)
  else:
   path('M-12 -19Q-37 -18 -27 4Q-40 14 -29 26L-35 42Q-13 39 -17 9M13 -19Q31 -14 25 6L33 22 23 30 15 2','#442f26',ink,2)
   path('M-20 -12q-10 9 -3 19t-4 22','none','#987152',3)
   for i in range(-20,22,9):dot(i,-17+abs(i)*.35,9,'#382f2c')
   path('M-18 -5H24L20 5H0L-6 -2Z',ink);line(6,-3,2,1,slate,2);dot(-16,3,5,'#a36a51')
   path('M-1 10q-10 12 -12 1M-1 10q8 -5 14 1t11 -3','none','#43291c',4)
 path('M27 8q15 -7 25 0t33 -4M41 16q23 5 36 -3','none','#abc8ca',1.2)
def iflook(k,pose):
 if pose=='look':group('glance','scale(-1 1)');head(k,pose);end()
 elif pose=='nod':group('nod','rotate(12)');head(k,pose);end()
 else:head(k,pose)
def figure(k,x,y,side,pose,lean=0,sz=1,hit=None,wear=0):
 group(k+'-'+pose,f'translate({x} {y}) scale({sz*side} {sz})')
 col={'B':'#1b2330','D':'#242731','P':'#252624','S':'#243963'}[k]
 edge={'B':gold,'D':bone,'P':'#b89251','S':'#dc545c'}[k]
 skin='#c89371' if k=='S' else col
 nod=pose=='nod'
 if nod:pose='sit'
 h={'sit':28,'release':76,'knee':76,'rise':77,'brace':108,'clash':112,'flag':139}.get(pose,130)
 b=-h;u=b-86
 if pose=='sit':lean=-28
 if pose in ['knee','release']:lean=22
 if pose=='rise':lean=12
 beat=s['beat_id'][-1]
 if pose=='sit' and n==23 and k=='P':gaze='watch'
 elif k=='P' and n==19:gaze='track'
 elif k=='P' and n==22 and beat=='B' and pose=='drop':gaze='pole'
 else:gaze='nod' if nod else pose
 feet=[(-59,-9),(62,-9)];knees=[(-17,b*.5),(52,b*.61)]
 if pose in ['knee','rise','release']:knees=[(-13,-12),(66,-76)];feet=[(-84,-9),(75,-9)]
 if pose=='sit':knees=[(61,-16),(56,-60)];feet=[(135,-9),(108,-9)]
 if pose=='brace':feet=[(-85,-9),(81,-9)];knees=[(-29,-44),(71,-69)]
 if pose in ('clash','press'):
  feet=[(-77,-9),(32,-9)];knees=[(-30,-53),(39,-62)]
 if pose=='step':feet=[(-36,-21),(49,-9)];knees=[(4,-57),(47,-80)]
 a(f'<path d="M-60 -3L{side*148} 28l69 1L65 -3Z" fill="#081318" opacity=".45"/>')
 path('M-108 1Q-22 -10 125 0Q2 11 -108 1',ink)
 def limb(pts,c,w):
  segment(*pts[:2],c,edge,w)
  segment(*pts[1:],c,edge,w*.91,True)
  dot(*pts[1],w*.39,c)
  X,Y=pts[1];path(f'M{X-6} {Y-2}q3 6 11 4','none',ink,1.6)
 for i,(knee,foot) in enumerate(zip(knees,feet)):
  limb([(-12+24*i,b),knee,foot],'#a3947e' if k=='D' else skin,(30 if k=='S' else 24)-i*3)
  if pose in ('clash','press','brace','knee','rise') and (i or pose in ('knee','rise')):
   group('weight-contact')
   x0,y0=knee
   path(f'M{x0-10} {y0-8}q10 7 17 -1m-13 4q5 4 12 0','none',ink,2)
   line(foot[0]-16,0,foot[0]+32,0,'#090f15',4)
   end()
  X,Y=foot;path(f'M{X-14} {Y-18}h23l4 15 15 5v7h-43Z',ink,edge)
 if k=='B':path(f'M{lean-28} {u-2}L-105 {b+18} -72 {b+12} -40 {b+27} 12 {b-15}Z','#1a2031',slate,3)
 group('torso',f'translate(0 {b}) skewX({-math.degrees(math.atan(lean/86))})')
 path('M-25 2L-44 -76 -23 -96 21 -97 42 -76 23 4Z',col,edge,3)
 if k=='S':
  path('M-32 -64H32Q53 -8 23 -3H-23Q-50 -16 -32 -64Z',skin,ink,2);path('M-28 -6H28L2 18Z',ink,'#d84250',5)
  path('M-49 -64L-54 -97 -42 -88 -36 -111 -23 -87 30 -87 39 -108 41 -85 55 -98 47 -63Z',col,gold,3)
  path('M-29 -79L29 -32M28 -79L-29 -32','none','#452f29',11)
  dot(-10,-63,11,'#9c2d36');dot(-10,-63,7,'#183556')
 if k in 'BP':
  for j in range(3):path(f'M-27 {-63+17*j}l27 10 27 -10','none',edge,3)
  box(-29,-20,58,15,ink)
  if k=='B':
   group('championship-plate')
   line(-27,-87,27,-24,'#61402a',20);dot(0,-57,23,gold);dot(0,-57,19,'#825626');dot(0,-57,14,gold);end()
  else:
   group('bronze-chain')
   for j in range(-4,5):dot(j*7,-41-abs(j)*4,4,gold)
   dot(0,-34,6,'#bc8a48');end()
   for j in [-1,1]:
    line(j*27,-15,j*37,20,gold,5);line(j*20,-8,j*37,-13,gold,4);dot(j*26,-20,4,gold)
 if k=='D':
  group('island-floral')
  for fx,fy in [(-26,-68),(22,-53),(-12,-34),(10,-16),(7,-63)]:
   for dx,dy in [(4,0),(-4,0),(0,4),(0,-4)]:dot(fx+dx,fy+dy,3,'#dd8136')
   dot(fx,fy,2,gold)
  end()
  path('M-19 -94L0 -64 19 -94M-29 -18H26','none',bone,5)
  path('M-24 -91L0 -57 24 -91M-28 -23H26','none',gold,2)
 if wear and k in 'BP': path('M-13 -66l-9 9m17 -6l-13 13m27 -9l-7 7','none',ice,2)
 end()
 # Lead with the shoulder. Retract the face, keeping the neck rooted at the collar.
 head_x=lean
 if pose in ('clash','press'):
  head_x=lean-({'D':15,'B':6,'P':49,'S':17}[k])
  path(f'M{head_x-10} {u-12}L{lean-12} {u+4}H{lean+12}L{head_x+9} {u-12}Z',bone if k=='D' else skin,ink,2)
 if n==1 and k in 'DP':gaze='opener'
 if n==14 and k=='P' and beat=='C':gaze='scan'
 if n==15 and k=='P' and beat=='B':gaze='heckle'
 angle=26 if n==8 and beat=='C' and k=='D' else -32 if n==10 and beat=='C' and k=='D' else -14 if n==10 and beat=='B' and k=='D' else -21 if n==20 and beat=='B' and k=='S' else 0
 group('head',f'translate({head_x} {u-28}) rotate({angle or (-14 if k=="S" and n==23 and pose=="sit" else -9 if k=="D" and wear and n!=13 else 0)})');iflook(k,gaze);end()
 drop=pose in ['sit','drop','flag','release']
 hand=(lean+67,u+36)
 tip=(hand[0]+45,hand[1]-122)
 if pose in ['brace','step']:tip=(hand[0]+85,hand[1]-55)
 if pose=='lower':hand=(lean+56,u+69);tip=(hand[0]+85,hand[1]+88)
 if pose=='clash':hand=(lean-72,u+65);tip=(hand[0]-(88 if k=='P' else 64),hand[1]-107)
 if hit:
  H,J=hit; hand=(lean+74,u+42) if pose!='press' else (lean-30,u+28);tip=(H,J)
  if k in 'SP':
   fac=(63 if pose=='press' else 51)/max(1,math.hypot(H-hand[0],J-hand[1]))
   tip=(H+(H-hand[0])*fac,J+(J-hand[1])*fac)
 if n==21 and k=='S' and beat=='A':
  hand=(lean+56,u+74);tip=(hand[0]+101,hand[1]-43)
  group('falling-earth')
  for dx,dy,rad in [(0,18,4),(8,26,6),(13,42,4),(20,59,3),(23,72,2)]:dot(hand[0]+dx,hand[1]+dy,rad,'#bf9465')
  end()
 if n==19 and k=='P' and beat=='A':hand=(lean+49,u+82);tip=(hand[0]+65,hand[1]-157)
 if pose=='release':hand=(92,-24)
 if pose=='sit':hand=(58,-47)
 if pose=='drop':hand=(66,-107)
 if pose=='flag':hand=(98,-239);flag(98,-72)
 other=(lean-56,u+82)
 if pose in ['rise','sit']:other=((-27,-10) if pose=='rise' else (-68,-10))
 if pose=='flag':other=(98,-185)
 if pose in ['clash','press']:other=(lean+32,u+29)
 if n==6 and beat in 'BC':
  if k=='B':
   other=(lean-51,u+95)
   group('plate-scuff')
   path(f'M{lean+28} {u+27}l12 8m-16 -3l10 8m-16 -3l8 7','none',ice,3)
   end()
  else:other=(lean-62,u+92)
 if pose=='sit' and n==13:
  if k=='D':hand=(lean+27,u-32)
  elif k=='B':hand=(int(lean*.66)+16,b-49)

 if n==8 and k=='D' and beat=='B':tip=(tip[0]+32,tip[1]-38)
 if n==8 and k=='D' and beat=='C':other=(lean+22,u+42)
 if pose=='carry':other=(-112,-98);hand=(64,-134);tip=(129,-34)
 if pose=='laugh':
  group('friendly-point');other=(-63,-119);hand=(132,-165);tip=(-100,-13)
  line(132,-165,170,-152,bone,8);dot(170,-152,4,bone);end()
 if n==8 and k=='D' and beat=='C':hand=(lean+81,u+32);tip=(lean+123,u-69)
 second_grip=((n==19 and k=='P') or (k=='D' and ((n==8 and beat=='B') or (n==12 and w==12 and beat=='B')))) and not drop
 if second_grip:
  dx,dy=tip[0]-hand[0],tip[1]-hand[1]
  reach=32/math.hypot(dx,dy)
  other=hand
  hand=(hand[0]+dx*reach,hand[1]+dy*reach)
 if n==1 and k=='B':other=(lean+3,u-6)
 if pose=='laugh':tool(k,*other,*tip)
 elif not drop:tool(k,*(other if second_grip else hand),*tip)
 for i,(X,Y) in enumerate([other,hand]):
  # For recoil the shaft hand is behind the torso. Keep its shoulder ipsilateral.
  rear=(i==0) != (pose in ('clash','press'))
  A=lean+(-27 if rear else 28);B=u+14
  ex=(A+X)/2+(-18 if rear else 8);ey=(B+Y)/2+22
  if n==6 and beat in 'BC' and not i and k=='B':ex,ey=lean-70,u+57
  if n==1 and not i and k=='B':ex,ey=lean-37,u+52
  if not i and pose=='carry':ex,ey=-61,-114
  if not i and pose=='rise':ex,ey=-24,-79
  if not i and pose=='sit':ex,ey=-76,-60
  if i and pose=='sit' and n==13:ex,ey=32,-72
  if pose=='flag' and not i:ex,ey=32,-168
  if pose=='laugh' and i:ex,ey=77,-188
  if k=='D':
   path(f'M{A} {B}L{ex} {ey} {X} {Y}','none',ink,22)
   segment((A,B),(ex,ey),'#242731',slate,20);dot((A+ex)/2,(B+ey)/2,4,'#dd8136')
   segment((ex,ey),(X,Y),bone if i else '#303338',slate,17,True)
   group('shirt-cuff',f'translate({X} {Y}) rotate({math.degrees(math.atan2(Y-ey,X-ex))-90})')
   box(-9,-20,18,11,bone);line(-9,-18,9,-18,slate,2);dot(5,-14,1.8,ink)
   end()
   if (wear or n==6 and beat=='B') and i:
    group('torn-seam')
    path(f'M{ex-10} {ey-7}l14 4 -7 6 16 9 -5 -11 7 -3 -13 -7Z',ink,slate,2.5)
    path(f'M{ex-7} {ey+3}l-4 7 6 -2 -2 6','none',bone,2)
    end()
  else:limb([(A,B),(ex,ey),(X,Y)],skin if k=='S' else col,24 if k=='S' else 19)
  grasp=second_grip or (i and not drop and pose!='laugh') or (not i and pose=='laugh')
  kind='grip' if pose=='carry' and not i else 'plant' if pose in ['rise','sit'] and not i else 'grip' if grasp or pose=='flag' else 'point' if pose=='laugh' else 'open'
  palm(X,Y,kind,{'B':slate,'P':'#629982','D':bone,'S':skin}[k],(math.degrees(math.atan2(tip[1]-Y,tip[0]-X))+90 if grasp else -45 if kind=='open' and i else 0))
 if n==1 and k=='B':
  group('quiet')
  path(f'M{lean-5} {u-9}v-16q4 -6 8 0v17Z',slate,ice,1.8)
  end()
 if n==6 and beat in 'BC' and k=='B':
  group('bright-metal')
  path(f'M{lean+8} {u+35}l15 8m-20 0l14 7m-16 0l9 6','none','#e2f6ff',4)
  end()
 if wear and k=='S':
  group('mud-left-knee')
  for dx,dy,radius in [(0,1,7),(-5,-4,3),(8,-9,2),(4,8,3),(-6,-14,2)]:
   dot(knees[0][0]+dx,knees[0][1]+dy,radius,'#735746')
  end()
 end()
def parked(k,x,side):
 tool(k,x,383,x-side*137,383,.77)
def prep(k,x):
 group('detail-'+k,f'translate({x} 0)')
 group('forearm-'+k)
 segment((-230,214),(-89,311),{'B':'#1c2633','D':'#35322c','S':'#bd8362','P':'#366353'}[k],gold if k in 'BP' else ice,53)
 if k=='D':
  line(-149,268,-116,290,bone,45)
  for j in range(3):dot(-215+j*16,226+j*11,6,'#de843b')
 if k=='S':line(-129,262,-151,296,'#a83239',12);line(-141,254,-163,288,'#293864',11)
 if k in 'BP':
  for j in range(3):line(-186+j*24,216+j*16,-212+j*24,256+j*16,gold,5)
 end()
 tool(k,-89,311,83,103,1.6)
 group('settle','translate(-89 311) scale(2.5)');palm(0,0,'grip',dict(B=slate,D=bone,S='#bd8362',P='#538772')[k],dict(B=32,D=46,S=57,P=22)[k]);end()
 if k=='B':
  group('idle-guard')
  path('M-102 297Q-92 271 -64 272L-62 284L-88 306Z',slate,ice,3)
  line(-39,248,62,125,bone,4)
  box(-140,357,280,39,ink);dot(22,371,31,gold);dot(22,371,22,'#85502b');dot(22,371,15,gold)
  end()
 elif k=='D':
  group('worn-wrap')
  path('M-72 282l19 16 19 -26 -18 -15Z','#24333d',slate,3)
  path('M-63 277l13 9m-5 -19l12 9q31 -2 26 26','none',bone,5)
  end()
 elif k=='P':
  group('shaft-wrap')
  for z in range(3):line(-78+z*10,278-z*12,-57+z*10,295-z*12,gold,6)
  end()
 elif k=='S':
  group('cup-rim')
  path('M47 75q50 -17 72 50Q74 119 47 75Z',ink,gold,6)
  end()
 end()
def grip(k,x,d):
 group('grip-'+k,f'translate({x} 0) scale({d} 1)')
 path('M-280 180L-131 182 -33 265 -68 377 -300 390Z','#263249' if k=='B' else '#252a32',ice,5)
 for j in range(4):line(-223,220+j*40,-100,259+j*23,slate,7)
 tool(k,-18,312,188,-153,2.4)
 for j in range(4):
  group('finger',f'translate({j*-9} {226+j*26}) rotate(21)');path('M-67 -14Q-21 -19 27 -12Q44 -1 26 10L-62 12Z',slate if k=='B' else bone,ink,3);line(-61,-12,19,-12,ice,3);line(-35,-9,-45,4,ink,3);end()
 path('M-133 236Q-143 194 -82 183L-21 205Q-9 228 -36 232L-80 222L-97 245',slate if k=='B' else bone,ink,4)
 path('M-185 44q50 -26 90 0t94 -4M-180 61q60 -30 101 5','none',ice,3)
 end()
def timber(x,y,angle,z):
 group('cross-of-thirteen',f'translate({x} {y}) rotate({angle}) scale({z})')
 box(-15,-355,30,355,'#895537');box(-121,-279,242,32,'#a97546')
 line(-10,-350,-10,-4,gold,2);line(-116,-272,116,-272,gold,2)
 path('M-74 -280L-23 -288Q0 -266 23 -288L74 -280 110 -227 69 -204 60 -222 60 -154 -60 -154 -60 -222 -69 -204 -110 -227Z','#a32c3e',bone,3)
 path('M-100 -238L-75 -223M100 -238L75 -223','none',bone,6)
 txt(-35,-259,'PURDY',18,'#ffffff') if angle else txt(-50,-235,'PURDY',28,'#ffffff')
 txt(-31,-177,'13',49,'#ffffff') if angle else txt(-52,-164,'13',76,'#ffffff')
 end()
def action(n,i,w):
 # Court seams establish distance. No contact or equipment in transit.
 if (n==10 and i>0) or (n==11 and i>0) or n==12 or (n==13 and i==0):
  group('crest-boundary')
  path('M205 337H815L924 405H96Z','none','#b29969',4)
  for x in (175,510,845):line(x,399,x,411,gold,4)
  end()
 if n==16 and i==0:
  group('quiet-amen')
  line(45,231,84,197,slate,15);line(116,231,92,197,slate,15)
  path('M75 203L85 171L89 170L99 203Z',bone,ink,2)
  line(88,173,88,200,slate,2)
  end()
 if n==8:
  group('boot-reference')
  path('M562 370l32 -4 38 14 -4 8 -53 -4Z','#797765')
  line(572,334,596,410,'#bbb197',3)
  for x in (582,628):line(x,386,x+4,398,gold,3)
  end()
 if n==22 and i<2:
  group('marker-control','translate(311 0)' if i==0 else 'translate(0 0)')
  path('M405 312H615L652 398H368Z','none','#c7ac71',4)
  end()
 if (n==7 and i in (0,1)) or (n==11 and i==2):
  group('gallery-collar')
  for x in (90,166):
   line(x,241,x+(18 if i or x==166 else 0),184,ink,33)
   group('gallery-gaze',f'translate({x+(24 if i else 18 if x==166 else 0)} 163) rotate({16 if i else -7})')
   path('M-17 -13Q5 -28 18 -9L24 3 17 4 12 17H-6L-19 5Z','#a88369',ink,2)
   path('M-21 4L-23 -12Q-6 -30 19 -14L17 -7 -7 -7 -10 3Z',ink)
   line(8,-3,16,-2,ink,3)
   end()
  segment((99,203),(125,210),slate,ice,15)
  segment((125,210),(163,194),slate,ice,13,True)
  palm(163,194,'grip',gold,-25)
  box(26,228,202,10,'#573c34')
  for x in (68,146):
   for j in range(4):line(x+j*4,229,x+j*4,234,ice,2)
  if n==11:dot(123,170,4,ink)
  end()
 if n==4 and i==1:
  timber(895,376,-10,.94);figure('B',204,374,1,'lower',4,.97);figure('D',765,374,-1,'carry',10,.97);return
 if n==4 and i==2:
  box(824,385,168,15,ink);timber(908,386,0,.92)
 if n==12 and i==2 and w==12:
  figure('B',313,375,1,'nod',0,1.04,wear=1);parked('B',313,1)
  figure('D',696,375,-1,'laugh',-8,1.04,wear=1);return

 g=n>=14;L,R='SP' if g else 'BD'
 if n==11 and i==0:grip('B',270,1);grip('D',750,-1);return
 if n==14 and i:figure('SP'[i-1],510,390,1 if i==1 else -1,'guard',10,1.19);return
 if n in [13,23] and i==2:
  box(196,69,628,232,ink)
  for j in range(2):
   txt(230,153+j*88,p['scoreproof']['labels'][j],30);line(712,154+j*88,792,154+j*88,gold,3)
  return
 if n in [20,21,22] and (n!=22 or i<2):flag(821 if n==22 and i==0 else 510 if n==22 else 803 if n==20 else 876,316)
 if n in [13,23] or n in [12,22] and i>=(2 if n==12 else 1):
  left=w in (3,8);wide=i!=1 or n in [12,22]
  for k,side,win in [(L,1,left),(R,-1,not left)]:
   if not wide and win:continue
   x=(290 if side==1 else 730) if wide else 510
   pose=('drop' if n==22 and i==1 else 'flag' if g and n==22 else 'drop' if g else 'lower') if win else 'sit'
   if win and n==22:x=510-side*94
   if win and n==13:x-=side*52
   if win and n==23:pose='flag'
   figure(k,x,375,side,pose,-6,.96 if wide else 1.17,wear=1)
   if g or not win:parked(k,x,side)
  return
 key=f'{n}{i}'
 if key=='121' and w==12:
  figure('B',337,374,1,'release',24,1.05,wear=1);tool('B',430,351,284,379);path('M480 149Q548 251 431 341','none',gold,2);figure('D',678,374,-1,'guard',19,1.05,wear=1);return
 if key=='121':
  figure('B',341,370,1,'brace',22,1.08,(184,-161),1);figure('D',680,370,-1,'drop',-31,1.08,wear=1);tool('D',609,261,539.72,196.12);return
 mode=('hit' if s['contact'] else 'open')
 if key in ['60','71','90','111','171','202']:mode='clash'
 if key in ['181','220']:mode='press'
 scale= .85 if 'wide' in s['shot_scale'] else 1.07
 sep=[219,186,253][i];lean=[14,4,-13][i];lean2=[7,22,-17][i]
 lft,rgt=('step','guard') if i==0 else ('guard','brace') if i==1 else ('brace','guard')
 if key in ['41','42','70','100','152','200']:lft=rgt='step';sep=263;lean=lean2=8
 if key in ['50','160','120']:sep=171;lean=lean2=12;lft=rgt='guard'
 if key=='120':lft,rgt=('step','guard') if w==8 else ('guard','step')
 if key=='91':lft=rgt='knee';sep=180
 if key in ['92','112','212','172','180','192','210']:lft=rgt='guard';lean=lean2=9
 if key=='172':lft='knee'
 if key=='180':lft='rise'
 if key=='192':lft='brace';lean=17
 if key=='151':
  for x in [457,563]:
   group('equal-map',f'translate({x} 300)')
   line(0,12,0,78,gold,6);line(-16,78,16,78,gold,5)
   path('M-37 -33L-12 -38 12 -33 37 -38V16L12 21 -12 16 -37 21Z',bone,ink,3)
   line(-12,-38,-12,16,'#ae986d',2);line(12,-33,12,21,'#ae986d',2)
   path('M-28 9L-11 -8 2 0 21 -21','none','#364f45',5)
   dot(21,-21,6,'#a4372b')
   if x==563:
    group('blank-reverse')
    path('M5 19L37 -12Q49 22 5 19Z',ice,ink,2)
    end()
   end()
 if mode=='clash':sep=68*scale;lean=35 if n%2 else 24;lean2=59-lean;lft=rgt='clash'
 if mode=='press':scale=.88;sep=68*scale;lean=25;lean2=34;lft=rgt='clash'
 if mode=='hit':sep=167*scale;lean=19;lean2=23;lft=rgt='brace'
 if key=='51':sep=118*scale;lean=17;lean2=22;lft=rgt='guard'
 if key=='61':sep=128*scale;lft='clash';lean=-8
 if key=='171':sep=66*scale;lean=30;lean2=34
 if key=='181':mode='clash';lft=rgt='clash';lean=33;lean2=26
 if key=='220':sep=78*scale
 for k,side,pose,t in [(L,1,lft,lean),(R,-1,rgt,lean2)]:
  x=510-side*sep
  hit=None
  if mode=='hit':hit=(sep/scale,-229+int(n%4)*12)
  if key=='61':hit=None if side==1 else (225,-152)
  if mode=='press':hit=(sep/scale,-312);pose='press';scale=.88;sep=68*scale
  if key=='220':
   advancing=(w==3)==(side==1)
   t=35 if advancing else 18
   x+=(65 if w==3 else -65)
   hit=((510+(46 if w==3 else -46)-x)*side/scale,-306 if w==3 else -237)
  if key=='50' and k=='D':pose='look'
  if key=='51':hit=(sep/scale+18+(76 if k=='B' else -76),-306 if k=='B' else -321)
  wear=n>=7 or key=='62' if not g else (n>=18 or key=='172' if k=='S' else n>=19 or key=='182')
  figure(k,x,374,side,pose,t,scale,hit,wear)
def plaque(x,y,w,label):
 box(x,y,w,56,ink);line(x,y,x+w,y,gold,2);txt(x+18,y+37,label,22)
def graphic(n,i):
 facts=p['manuscript_layout']['exact_static_fact_blocks']
 if n==1:
  for j,k in enumerate('BDSP'):figure(k,[119,362,656,897][j],378,1 if j%2==0 else -1,'guard',6,.83)
 elif n==2 and i<2:
  for j in range(2):plaque(72+j*470,320,415,facts[i*3+1+j])
 elif n==3 and i:
  prep('BS'[i-1],248);prep('DP'[i-1],762);line(510,0,510,440,ink,18)
 elif n in [3,4,15]:
  for j,f in enumerate(facts):plaque(44,70+81*j,932,f)
 elif n==24 and i<2:
  for j in range(7):
   x=j*155+39;y=175+r.randint(-18,28)
   path(f'M{x-90} 440L{x-55} {y+34}q45 -141 105 0l39 {410-y}Z',r.choice(['#263346','#394455','#414858']),slate,4)
   dot(x,y,39,ink);path(f'M{x-45} {y+8}l82 20 -3 31 -84 -19Z','#76474a' if j%3==0 else '#647886')
   path(f'M{x+37} {y}q37 -18 79 0','none',ice,3)
  group('reaction')
  if i==0:
   for shoulder,elbow,wrist in [((283,330),(356,238),(441,165)),((667,330),(608,220),(504,167))]:
    segment(shoulder,elbow,gold,ink,32);segment(elbow,wrist,gold,ink,26,True)
   for x,y in [(441,165),(504,167)]:dot(x,y,13,gold)
   palm(441,165,'open',bone,-127);palm(504,167,'open',bone,132)
  else:
   for shoulder,elbow,wrist in [((247,335),(326,239),(387,208)),((662,327),(595,239),(550,208))]:
    segment(shoulder,elbow,ice,slate,30);segment(elbow,wrist,ice,slate,24,True)
   for x in (387,550):dot(x,208,14,ice);palm(x,208,'grip',gold,24 if x<500 else -24)
  end()
  box(0,348,1020,92,ink);line(0,348,1020,348,gold,5)
 elif n==24:
  for x in [100,511]:
   box(x,56,405,335,'#c0b391')
   for j in range(9):line(x+28,104+30*j,x+372,104+30*j,'#716955')
  line(658,67,658,373,'#825648',4)
  txt(690,98,'MARGIN',22,ink)
 elif n==25:
  names=[['The Chili Cheesers','El Niño','The LLC','Mud Dogs','ObiWan Jacoby'],['Seven Deadly Chins','Red Leopards','D0nkey K0ng'],['','']][i]
  for j,f in enumerate(names):plaque(201,218-len(names)*36+j*72,618,f)
 elif n==27 and i==0:
  for j in range(7):
   box(38+j*42,370-38*j,435-j*42,37,'#324453')
   path(f'M{38+j*42} {370-38*j}H473','none',slate,2)
  for j in range(11):
   x=572+41*j
   path(f'M{x} 408l-9 -385 19 -16 9 401Z',ink)
  for j in range(12):
   a(f'<path d="M0 {164+j*20}q298 -68 540 0t490 -8" stroke="#b1ccd7" opacity=".12" stroke-width="30" fill="none"/>')
  box(503,0,14,440,ink)
 elif n==27 and i==1:
  for x in [172,590]:path(f'M{x} 367V133l127 -90 127 90v234Z',ink,slate,6)
 elif n==27 and i==2:box(0,0,1020,440,ink);txt(287,235,p['title'],53,bone,True)
 else:
  for j in range(2):
   x=75+530*j
   if n==26 and i<2 and i!=j:continue
   plaque(x,90,340,'');path(f'M{x+170} 146v80H510v86','none',gold,4)
  if n!=26 or i==2:plaque(342,312,336,'')
notes=[
'Separate stone from woodland. The four silhouettes carry equal weight.',
'Hold both open rails. Leave the championship unclaimed.',
'Cut between separate rooms on matching metal edges.',
'The Cross of Thirteen  /  Leave the jersey below the stairs.',
'Match the timber in steel. One glance back is enough.',
'Follow the compressed sleeve into a visible tear and plate scuff.',
'Restore both feet on the landing before the shoulder check.',
'Read the crossing through the negative space between gloves.',
'Keep the lens low until both knees leave the stone.',
'Establish the crest before the bind. The belt stays fixed.',
'Let the grips share one frame. End on equal breathing room.',
'Cut from the same reset. Hold the release long enough to read.',
'Allow space around the seated figure. Cut away to the board.',
'Pick out gold against pine, then hold three separate eye lines.',
'Give both lanes equal light and the same distance.',
'Keep the shaft crossing below the prongs. Separate both hands on recoil.',
'Watch the weight pass from a broad stance to one knee.',
'Lead with the support hand, then follow the shoulder through.',
'Three reactions share one center of gravity. Follow the muddy knee.',
'Reestablish the clearing. Keep the neutral cloth out of both grips.',
'Let the last vibration die with space between the tools.',
'Hold both resting tools in view before the standard rises.',
'Keep the loser in the clearing. Detach the board from the action.',
'Match the cold breath between two separate protected galleries.',
'Count five, then three, then two. Keep the last two names empty.',
'Converge the rails only after both results are certified.',
'Leave the gate shapes empty. End on a single title.']
manifest=[]
current={t['id']:t for t in json.load(open('contract.json'))['pages']}
for p in D['pages']:
 n=p['slot'];w=p.get('winner_team_id');name=p['id'];out=[]
 page=current[name]
 p['shots']=page['shots']
 p['season_direction']['week10_physical_page']=page['png_plan']['reference']
 p['season_direction']['staging']=page['png_plan']['composition']
 if P('../studies/'+name+'.svg').exists():pins[name]=hashlib.sha1(b'blob '+str(len(blob:=P('../studies/'+name+'.svg').read_bytes())).encode()+b'\0'+blob).hexdigest()
 else:pins[name]=next(q['predecessor_git_blob'] for q in json.load(open('lineage.json')) if q['id']==name)
 a('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1640" viewBox="0 0 1600 1640"><defs><clipPath id="frame"><rect width="1020" height="440"/></clipPath><clipPath id="half"><rect width="510" height="440"/></clipPath></defs>')
 box(0,0,1600,1640,'#101921');txt(35,43,'PLAYOFF ISLAND     /     '+name+'     /     '+('CONDITIONAL STUDY' if p.get('condition') else 'DRAWING STUDY'),21,gold);txt(34,107,p['title'],46,bone,True)
 txt(1060,46,'WEEK 16.2    /    PREPRODUCTION',19,ice);txt(1060,99,'FINAL ART HELD',23,gold)
 for i,s in enumerate(p['shots']):
  r=random.Random(s['beat_id']);y=150+470*i;g=14<=n<=23 or n in [2,24] and i==1 or n==3 and i==2
  group(s['beat_id'],f'translate(24 {y})');a('<g clip-path="url(#frame)">')
  # Selective optical push on single-focus beats. All unheld weapons stay visible in release masters.
  zoom={(5,1):(1.02,510,32),(6,0):(1.52,510,78),(7,1):(1.06,445,65),(8,1):(1.28,510,70),(9,1):(1.10,510,98),(10,0):(1,510,0),(11,1):(1.06,510,80),(13,1):(1.0,510,120),(16,1):(1.24,510,50),(17,1):(1.12,510,85),(18,1):(1.04,510,10),(19,1):(1.04,510,55),(20,2):(1.02,510,16),(21,1):(1.21,510,39),(22,0):(1,510,10),(23,1):(1.0,510,120)}
  if (n,i) in zoom:
   z,cx,cy=zoom[n,i]
   group('framing',f'translate({cx*(1-z)} {-cy*(z-1)}) scale({z})')
  if n==1:
   world(True,False);a('<g clip-path="url(#half)">');world(False,True);end();box(505,0,10,440,ink)
  elif n in [25,26,27] or n in [3,4,15] and not i or n in [2,24] and i==2:box(0,0,1020,440,'#21303b')
  else:world(g,n==4 and i==2 or n in [7,10] and i==0,n>=10)
  if 5<=n<=11 or 16<=n<=21:
   group('diffuse-key')
   sky='#ebdac0' if n<12 else '#d4bc8b'
   edgeX=70+((n*47+i*77)%320)
   a(f'<path d="M{edgeX} 0h142l351 440H{edgeX+114}Z" fill="{sky}" opacity=".07"/>')
   end()
  if n==3 and i:
   # Opaque split behind prep keeps both rooms geographically separate.
   box(0,0,1020,440,'#192e2e' if g else '#22334a')
   for x in (0,515):
    box(x+31,28,439,378,'#233838' if g else '#31445b')
    for j in range(7):
     if g:line(x+58+j*65,28,x+58+j*65,403,'#192c2a',5)
     else:line(x+31,52+j*54,x+469,52+j*54,'#203046',4)
    line(x+34,400,x+467,400,gold,3)
  if n<4 or n in [4,15] and not i or n>=24:graphic(n,i)
  else:action(n,i,w)
  if (n,i) in zoom:end()
  end();end()
  txt(1060,y+30,s['beat_id']+'     /     '+('CONTACT · HELD' if s['contact'] else 'NO CONTACT'),21,gold)
  wrap(y+75,s['shot_scale'].upper(),19,ice)
  yy=wrap(y+141,s['direction'])
  assert yy<y+425,(name,yy-y)
  if s['contact']:assert set(s['feature_keys'])<=set(S['fixtures'][int(g)]['contact_features'])
  wrap(y+398,' / '.join(s['feature_keys']).replace('_',' '),16,ice)
  line(24,y+454,1576,y+454,'#425564')
 if n==1:
  a('<g transform="translate(0 493)">');txt(40,258,'Single tableau',38,gold,True);txt(40,328,page['exact_static_copy'][3],26);end()
 txt(30,1605,notes[n-1],24,bone,True);a('</svg>')
 info=p['season_direction']
 base=950 if n==1 else 1640
 out.pop()
 box(0,base,1600,172,'#172731')
 txt(35,base+40,info['fictional_island_time']+'    /    '+info['light']+'    /    Week 10 PNG '+str(info['week10_physical_page']),23,gold)
 for row,ss in enumerate(textwrap.wrap(info['staging'],92)):txt(35,base+83+row*30,ss,23,bone)
 a('</svg>')
 raw=''.join(out)
 if n==1:raw=raw.replace('1640','950',2).replace('y="1605"','y="905"').replace('height="1640"','height="950"')
 raw=raw.replace(f'height="{base}" viewBox="0 0 1600 {base}"',f'height="{base+232}" viewBox="0 0 1600 {base+232}"')
 raw=raw.encode();P('boards/'+name+'.svg').write_bytes(raw)
 manifest.append(dict(id=name,predecessor_git_blob=pins[name],study_sha256=hashlib.sha256(raw).hexdigest(),beats=[s['beat_id'] for s in p['shots']],condition=p.get('condition'),render_authorized=False))
P('lineage.json').write_text(json.dumps(manifest,indent=2))

