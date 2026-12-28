from pathlib import Path as P
import json,html,textwrap
exec(P('study_pass.py').read_text().split('D=json')[0])
exec(P('study_pass.py').read_text().split('pins=json')[1].split('\n',1)[1].split('def flag')[0])
exec('def head'+P('study_pass.py').read_text().split('def head')[1].split('def iflook')[0])
red='#ac4c45';tan='#cc956a';dark='#182332'
def chair(x):
 path(f'M{x} 342l-14 -94h68l16 94M{x-10} 308h82',dark,gold,5)
def actor(k,x,y,z=1,d=1,pose=0):
 group(k,f'translate({x} {y}) scale({d*z} {z})')
 path('M-74 3Q-14 -10 93 0Q10 15 -74 3',ink)
 c=dict(J='#bcaa86',M='#314c79',C=red,E='#3c78a3',L=bone,Z='#75774b',W='#333c47',K='#282632',B=ink,D=bone,H='#a54f4c',P='#286758',R='#d6a153')[k]
 if k in 'MRK':
  for i in [-72,-40,27,58]:
   h=i+(-9 if i<0 else 9)
   joint=(i-10 if i<0 else i+13,-29)
   segment((i+6,-65),joint,c,slate,20)
   segment(joint,(h+8,-6),c,slate,13,True)
   if k!='K':
    path(f'M{h} -10q18 -5 24 7l-4 4h-21Z',c,ink,2)
    for j in (11,16):line(h+j,-5,h+j+2,0,ink,1)
   if k=='K':
    h=i+(-9 if i<0 else 9)
    path(f'M{h-2} -14h20l9 15h-31Z',ink,slate,2)
  path('M-66 -88Q-104 -124 -111 -89M-78 -53Q-97 -115 -22 -106L60 -102Q103 -57 47 -41L-57 -39Z',c,ink,4)
  if k=='R':path('M-68 -84Q-113 -157 -123 -123Q-103 -121 -79 -65Z',gold)
  if k!='K':
   if k=='M':
    box(-42,-104,82,59,'#8d8963');path('M12 -105L45 -45',ink,gold,6)
    for t in range(5):dot(18+t*6,-90+9*t,4,ink);dot(18+t*6,-90+9*t,2,gold)
   dot(64,-88,35,c);dot(83,-77,16,tan);dot(96,-81,6,ink);dot(76,-94,4,bone)
   path('M34 -102l15 41 8 -38Z',ink)
   if k=='M':path('M16 -108h96l-21 -9 -10 -18h-35l-6 20Z','#968961',ink)
   end();return
  box(-55,-89,44,43,'#73432c');line(-55,-73,-11,-73,gold,3)
  path('M41 -150L-81 -96 -14 -91 55 -118Z',red,gold,4)
  group('upper','translate(39 -65)')
 else:
  for j in [-1,1]:
   joint=(j*21+4,-36)
   segment((j*13,-69),joint,c,slate,25)
   segment(joint,(j*25,-7),c,slate,21,True)
   path(f'M{j*25-9} -10h15l15 8v4h-30Z',ink,slate,2)
 group('gesture',f'rotate({pose} 0 -65)')
 path('M-25 -42L-35 -134Q-6 -161 34 -131L29 -46Z',c,gold if k in 'BP' else ink,3)
 if k=='P':path('M-30 -73H30L40 -30L5 -40 -39 -33Z','#104333',gold,3)
 if k=='C':path('M-29 -128L-16 -120 0 -124 15 -119 30 -130','none',gold,3)
 if k=='J':path('M-22 -134L24 -79M25 -135L0 -109','none',bone,4)
 if k=='E':
  path('M-24 -104Q-73 -132 -36 -161L-45 -189M16 -120Q66 -146 34 -176','none',ice,6)
  for z1 in range(5):dot(-40+z1*17,-135-(z1%2)*7,11,slate)
 if k=='L':
  path('M-35 -120L-62 -70 -70 -26H-33L-26 -74Z','#693e31',gold,3);line(-58,-55,-40,-55,gold,4);line(-50,-63,-50,-48,gold,4)
 if k=='W':path('M-39 -66L-49 -119Q-44 -159 1 -148Q58 -153 43 -109L33 -65Z',c,ink,3)
 if k=='H':
  path('M-35 -128Q-54 -103 -41 -46L-7 -42H35Q58 -106 27 -133Z',c,ink,3)
  path('M-24 -141Q-48 -52 0 -66Q43 -64 24 -141Z',tan,ink,2)
  path('M-36 -62H34L39 -34L5 -32 0 -49 -6 -32 -37 -34Z','#26334b',red,4)
  path('M-21 -138L-34 -105 -25 -94 -35 -59M15 -137L32 -111 26 -103 37 -60','none',bone,5)
 if k=='W':
  path('M-41 -125Q-62 -81 -44 -52H41Q59 -72 40 -136Z',c,ink,3)
  path('M-24 -141Q0 -122 20 -143M-8 -135L-10 -107M7 -134L10 -110','none',slate,3)
 if k in 'JCLWEZ':
  path('M-27 -68H30L38 -33L7 -30 0 -46 -8 -30 -37 -34Z',c,ink,3)
  line(-28,-65,30,-65,slate,3)
 if k=='B':path('M-25 -126L0 -81 23 -130M0 -81L-14 -48','none',gold,3)
 if k=='Z':
  path('M-10 -140L0 -79 16 -142Z',red)
 if k=='K':path('M-42 -82L-54 -134Q-41 -165 18 -152L49 -139 37 -70Z',c,ink,5)
 skin=tan if k in 'JCWLH' else c
 w=31 if k=='K' else 25 if k=='W' else 19
 for j,(shoulder,elbow,wrist) in enumerate([((-25,-124),(-36,-80),(-14,-69)),((22,-123),(46,-89),(74,-97))]):
  if b==2 and k=='W':continue
  if k=='B' and j:elbow,wrist=(43,-81),(23,-91)
  if k=='B' and pose==7:
   elbow,wrist=((60,-95),(80,-66)) if j else ((-52,-83),(-28,-93))
  if k=='H' and not j:elbow,wrist=(-59,-132),(-22,-166)
  if k=='K' and b==1:
   elbow,wrist=(((48,-78),(82,-43)) if j else ((-48,-83),(-24,-54)))
  if k=='K' and b==2 and j:elbow,wrist=(47,-79),(72,-61)
  if k=='W' and b==0 and j:elbow,wrist=(54,-111),(74,-97)
  segment(shoulder,elbow,tan if k=='W' else c,slate,w)
  segment(elbow,wrist,tan if k in 'LWCHJ' else red if k=='Z' else c,slate,w*.85,True)
  if k=='L':
   group('damp-cuff',f'translate({elbow[0]} {elbow[1]}) rotate({-16 if j else 24})')
   box(-10,-8,20,14,bone);line(-10,4,10,4,slate,3)
   end()
  if j and k in 'PJHDW':continue  # Grip is drawn once, over its prop.
  if k=='Z' and j:dot(*wrist,8,red)
  elif k=='K' and b==1 and not j:palm(*wrist,'grip',c,-35)
  elif k=='K' and b==2 and j:palm(*wrist,'plant',c,-8)
  else:palm(*wrist,'grip' if j or k=='L' else 'open',skin,5 if j else -45)
 if k=='Z':
  for u in range(3):path(f'M{74+u*3} -98l4 11 3 -4','none',bone,2)
  for u in range(4):dot(-26+u*5,-122+u*15,5,ink)
 if k=='K' and b==1:
  path('M82 -43L87 -31','none',c,7)
  group('pencil-held')
  line(-38,-77,-7,-35,gold,4)
  path('M-9 -34l5 5 -1 -8Z',bone)
  path('M-31 -56Q-24 -62 -17 -56L-21 -50 -29 -49Z',c,slate,1.5)
  end()
 group('face','translate(0 -165)'+(' rotate(10)' if k=='D' else ' rotate(-8)' if k=='H' else ''))
 if k in 'BDHP':head(k,'track' if k=='P' else 'still')
 else:
  dot(0,0,26,tan if k in 'JCWL' else red if k=='Z' else c)
  if k in 'CWK':path('M-25 -3Q-22 36 9 31L25 7 -1 14Z',ink)
  if k=='J':path('M-25 3L-28 -19 7 -30 28 -12 -10 -4Z',gold)
  if k in 'ZK':
   dot(-20,-20,10,c);dot(18,-20,10,c);dot(16,8,14,'#634538');dot(23,4,5,ink)
   if k=='Z':
    for x0,y0 in [(-17,-8),(-10,0),(-15,7),(-7,14),(-6,-14),(1,-17)]:
     dot(x0,y0,4,ink);dot(x0,y0,2,red)
    dot(15,-5,5,gold);dot(16,-5,2,ink)
  if k=='Z':path('M-22 -8L-30 -34 -7 -21 22 -37 23 -9Z',red,ink,2)
  if k=='E':
   for i in range(4):dot(i*15-25,-19-(i%2)*8,16,slate)
   path('M-10 -21L0 -10 -8 -2 4 17','none',ice,4)
  dot(12,-5,3,ice)
  if k in 'LZE':
   group('shades', 'translate(0 9) rotate(-6)' if k=='Z' and b==1 else '')
   for x0 in (-10,11):
    box(x0,-11,15,11,ink if k=='L' else gold if k=='Z' else ice)
    line(x0+2,-6,x0+6,-9,slate,2)
   line(5,-8,11,-8,ink,3);end()
  if k=='C':path('M-49 -17L-24 -26 -18 -48 18 -46 25 -27 56 -19Z',gold)
  if k=='K':
   path('M-20 -5Q-9 -15 10 -10L26 -6L18 2L6 -2L-10 2Z',ink)
   path('M-8 7Q8 -3 26 5Q39 15 22 21H0Z','#735849',ink,2)
   dot(6,-4,2,gold);dot(19,-4,2,gold);dot(18,8,2,ink);dot(25,8,2,ink);line(8,15,26,15,ink,2)
  if k=='K':path('M-26 -15L20 -23 50 -10 -26 -6Z',red,bone)
 end()
 if k=='H':
  group('shade-tip')
  path('M-24 -163L-15 -170 -9 -170','none',tan,4)
  dot(-21,-164,5,tan);end()
 if k=='K':end();end()
 if k=='P' and z==1.0:path('M74 -94V-202M28 -201Q74 -231 126 -201Z','#52646a',gold,4)
 if k=='P' and z!=1.0:path('M74 -94V-256M-12 -245Q74 -326 160 -245Z','#52646a',gold,4)
 if k=='P':
  group('parasol-fingers');palm(74,-97,'grip','#629982');end()
 if k in 'JHD' or k=='W' and b!=2:
  if k=='W':
   group('towel-snap','rotate(-53 74 -97)')
   for xx,yy in [(88,-27),(102,-38),(108,-32),(98,-16)]:dot(xx,yy,2,gold)
  box(62,-95,28,63,bone);box(62,-55,28,6,red if k=='D' else gold)
  palm(74,-98,'grip',tan if k!='D' else bone)
  if k=='D':
   path('M74 -58l-9 -11 11 4 8 -6 -4 12Z','#235f39');dot(76,-58,3,red);dot(-15,-68,4,gold)
  if k=='H':path('M76 -83v20m-7 0q7 -12 14 0Z',gold,gold,2)
  if k=='W':dot(76,-76,10,slate);dot(72,-78,2,ink);dot(80,-78,2,ink);end()
 if k=='B':
  group('belt-in-custody','translate(-4 -12) scale(-1 1) rotate(-12 18 -85)' if pose==7 else 'rotate(-12 18 -85)')
  box(2,-93,42,17,gold);dot(13,-85,13,ink);dot(13,-85,10,gold)
  end()
 if k=='E':path('M62 -20V-127Q84 -166 106 -127V-20Z','#456984',ice,4);line(64,-75,103,-96,ice,6)
 if k!='K':end()
 end()
def scene(i):
 group('frame',f'translate(30 {164+i*474})')
 box(0,0,1020,416,['#516b79','#473c38','#33455e'][b])
 if b==1:
  for x in range(0,1000,180):box(x,0,166,171,'#647281')
  path('M0 210L1020 160V416H0Z','#372e2c')
 else:
  path('M0 176Q140 91 351 157T1020 112V379H0Z','#344951')
  for x in range(0,1020,85):line(x,191,x+44,191,ice,2)
  path('M0 260L1020 208V416H0Z','#24303a')
  for x in range(0,1200,121):line(x,241,x-185,416,slate)
 if b in (0,2):
  group('salt-and-sand')
  for j in range(42):
   xx=(675 if b==0 else 354)+(j*59)%240
   yy=312+(j*17)%57
   if b==2 and i==2 and any(abs(xx-x)<10 for x in [395,465,511,581]):continue
   dot(xx,yy,1+j%3,'#caa576')
  if b==2 and i==2:
   group('chair-tracks')
   for x in [395,465,511,581]:
    shift=-31 if x<490 else 31
    line(x+shift,365,x,342,ink,11);line(x+shift,369,x,346,gold,2)
   end()
  end()
 if b==0:
  if i==0:
   actor('M',146,353,1.18);actor('J',425,305,1.23,-1);actor('R',603,368,.88,-1);actor('C',872,323,1.14,-1);dot(302,353,9,bone);dot(821,341,16,red)
  if i==1:
   actor('E',138,320,1.28);actor('L',360,353,1.48);actor('Z',861,353,1.48,-1);line(470,209,752,209,gold,7)
  if i==2:actor('W',181,348,1.46);actor('K',485,356,1.32,-1);path("M676 322V346H781V322M796 322V346H901V322","none",gold,5)
 elif b==1:
  if i==0:
   path('M0 65L324 108 423 199 303 230 0 165Z',bone);group('cord-hand','translate(425 195) rotate(94) scale(4)');palm(0,0,'grip',tan);end()
   group('four-open-parlays')
   for j in range(4):
    x=478+j*103
    box(x,18,93,91,bone)
    line(x+10,32,x+77,32,slate,3)
    dot(x+16,45,5,ink);dot(x+16,45,3,bone)
   end()
   path('M492 83L917 57 968 310 527 368Z','#bda57f',ink,9)
   for j in range(6):line(528,97+j*40,908,55+j*40,ink,2)
   group('spill')
   for x,y,z in [(296,287,64),(296,287,40),(296,287,19)]:
    path(f'M{x-z} {y}q{z} -18 {z*2} 0q-{z} 18 -{z*2} 0','none','#b2cdd0',3)
   end()
   group('cord-vibration')
   path('M452 197Q489 167 520 200T591 202L1005 235','none',gold,8)
   dot(477,181,8,ice);dot(476,178,3,bone)
   path('M401 137q27 -18 51 0M392 125q36 -24 68 0M422 255q29 17 49 -8','none',ice,4)
   end()
  if i==1:
   actor('Z',101,277,1);actor('L',260,361,1.29);actor('K',702,358,1.28,-1)
   box(328,235,307,16,'#80583c');path('M353 235q14 -18 28 0t28 0L532 235H584','none',gold,5);dot(532,235,6,ink);dot(355,235,7,tan)
  if i==2:
   box(108,44,804,320,bone);txt(145,99,'THE LOOK BOOK HEIST',30,ink,True);txt(145,152,'THE LOOK BOOK HEIST',30,ink,True);line(140,172,874,172,gold,6);line(725,89,867,89,red,7);line(725,141,834,141,red,7)
   txt(144,219,'Three Dreaded Snake +22.5',32,ink);txt(144,270,'Dr. Duckhook to win',32,ink);txt(144,323,'Duckhook / HMB   ·   Over 311.5',32,ink)
 else:
  if i<2:
   chair(557);chair(807)
   if pair[0]=='B':
    group('arrival-towel')
    path('M544 247H602L610 302L554 310Z',bone,ink,2)
    path('M555 275Q570 254 592 275ZM555 282H593M557 287H592',gold,ink,4)
    end()
   actor(pair[i],(427 if pair[i]=='B' else 392) if not i else 703,350,1.15 if pair[i]=='P' else 1.6,1 if not i else -1,7 if not i else 0)
  else:
   for j,k in enumerate('JMCE LZ'.replace(' ','')):actor(k,[62,204,332,456,575,688][j],200,.77,1 if j<3 else -1,[9,0,-6,12,3,-9][j])
   box(739,121,74,14,ink);line(739,135,813,135,gold,3)
   actor('K',915,170,.66,-1,12);actor('W',489,308,.84,-1,0)
   actor(pair[0],147,361,1.15);actor(pair[1],855 if pair[1]=='P' else 792,361,1.0,-1)
   chair(396);chair(511);actor('R',316,348,.62,-1)
   if pair[0]=='B':
    group('tray-towel')
    path('M385 248H433V278H390Z',bone,ink,2)
    path('M393 262Q403 250 416 262ZM393 267H417',gold,ink,2)
    end()
   group('welcome')
   for shoulder,elbow,wrist in [((466,205),(442,232),(411,248)),((514,205),(539,230),(552,248))]:
    segment(shoulder,elbow,tan,ink,21);segment(elbow,wrist,tan,ink,18,True)
   for x in (411,552):palm(x,248,'grip',tan,0)
   if pair[0]!='B':box(399,252,46,28,bone)
   box(522,252,46,28,bone)
   line(399,274,445,274,gold,3);line(522,274,568,274,gold,3)
   end();path("M515 135C576 183 621 276 538 300Q473 318 430 248","none",gold,6);dot(430,248,9,red);dot(642,323,10,bone)
 box(0,374,1020,42,ink);txt(18,403,labels[i],22,ice)
 end()
 txt(1080,204+i*474,'ABC'[i]+'   /   '+p['shots'][i]['beat_id'],23,gold)
 y=253+i*474
 for t in textwrap.wrap(p['shots'][i]['direction'],37):txt(1080,y,t,22);y+=31
for p in json.load(open('contract.json'))['pages']:
 if not p['id'].startswith('LB'):continue
 b='ABC'.index(p['id'][3]);pair=[{8:'B',12:'D',6:'P',3:'H'}[x] for x in p.get('arrivals',[])]
 labels=[['Mud Dogs   /   ObiWan Jacoby + retriever   /   The Chili Cheesers','El Niño   /   The LLC   /   Red Leopards','Seven Deadly Chins   /   D0nkey K0ng   /   two chair widths'],['Babb   /   four open parlays   /   damp cord','Zeek   /   Babb   /   Wilson Look','Two Heists   /   identical legs   /   no settlement'],p['cast'][-2:]+['Eight regulars   /   two arrivals   /   no finalists']][b]
 out=['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1640" viewBox="0 0 1600 1640">']
 box(0,0,1600,1640,ink);txt(33,53,f"THE ISLAND NARROWS    /    {p['slot']:02}    /    {p['time']}    /    {p['id']}     •     STAGING STUDY     /     HELD",23,gold);txt(30,120,p['title'],49,bone,True)
 for i in range(3):scene(i)
 txt(35,1600,'LOSERS BEACH    /    EDITORIAL BLOCKING ONLY     •     ADMISSION, CAMERA AND NATIVE PROOF PENDING',22,ice)
 a('</svg>');P(p['board']).write_text('\n'.join(out))

