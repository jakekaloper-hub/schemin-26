from pathlib import Path as P
import json,re,itertools,hashlib
def save(f,d):P(f).write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
src=P('../R2_APPROVED_27_FOLIO_CONTRACT.json')
base=json.loads(src.read_text())
old=P('../R2_APPROVED_27_READER_MANUSCRIPTS.md').read_text()
cast=['Jake Kaloper','Bobby Mitchell','Brandon Pryor','Manning Welty','David Babb','Kevin Zeek','Ben Whipple','Wilson Look']
names={8:'Byars',12:'Duckhook',3:'Hollingshead',6:'Pitts'}
teams={8:'His Majesty’s Blood',12:'Dr. Duckhook',3:'Slob on my Dobb',6:'Three Dreaded Snake'}
def add(slot,id,title,time,copy,shots,people,gate):
 pages.append(dict(slot=slot,id=id,title=title,time=time,exact_static_copy=['ROUND 2 PLAYOFFS',title]+copy,shots=[dict(beat_id=id+k,direction=s,contact=False) for k,s in zip('ABC',shots)],cast=people,gate=gate,board='boards/'+id+'.svg',render_authorized=False,release_eligible=False))
pages=[]
for a in base['pages']:
 n=a['slot']
 slot=n+(n>=4)+(n>=14)+(n>=26)
 p={k:a[k] for k in ['id','title','exact_static_copy','shots','deterministic_data_fields','render_authorized','release_eligible']}
 p.update(slot=slot,source_slot=n,board='boards/'+a['id']+'.svg',inherit_all_controls_from=a['id'])
 pages.append(p)
 if n==3:
  add(4,'LB-A','Room for Two','10:05',[
  'Last week the house lost. Wilson Look opened a fresh page. Eighteen bets. The last one read', 'BROCK PURDY UNDER 20.0', 'Babb measured the same two balls a third time.',
  '“We’re short two chairs,” Whipple said.',
  'Jake counted. Eight regulars. Eight chairs.',
  '“Ben, we’ve got enough.”',
  'Whipple shook the sand out of his towel. “Till supper.”'],[
  '28 mm, knee height on the sheltered terrace. Mud Dogs noses the jack. Jake checks the retriever with a striped towel. Pryor guards the red ball with his foot. Keep both dogs separate.',
  '50 mm across the same diagonal. Welty braces the cloud-striped board against the wind. Babb draws the cord taut. Zeek holds the far end in two claws, amber lenses just above the line.',
  '40 mm profile. Whipple snaps his mask towel toward an empty strip of deck. Look shifts his four hooves clear. Leave two chair widths bare. Carry the white towel edge into the red jersey on stone. The prop stays in narration. No betting handoff.'],cast,'Requires eight spectator admissions and terrace clearance. Fictional morning intercut.')
 if n==13 and a['id'].endswith('W12'):
  add(15,'LB-B','The Look Book','14:55',[
  'Babb laid his bocce cord across two entries in The Look Book. Both said THE LOOK BOOK HEIST.',
  'Pitts getting 22½. Duckhook to win. Over 311½ at the Crown Stair.',
  '“Same three picks,” Babb said. “How come they got two different prices?”',
  'Look glanced at the cord. “How far was that ball?”',
  '“Which time?”'],[
  '65 mm from table height in the common tavern. Follow the damp cord past Babb’s cuff to four open parlay slips fanned beneath the ledger. A cold window stripe catches the wet fibers.',
  '35 mm unobstructed side master. Look plants four hooves and pins the string with one finger. Pencil in the other hand, tip clear. Babb keeps his end. Zeek, who went out to Hollingshead, tilts his shades down.',
  '85 mm overhead insert. Portable THE LOOK BOOK slip. Align both Heists. Set both 20:40 and 21:03 CT projections in editorial type outside the ledger. Show the shared legs once. Mark the two price cells with unequal ticks. Conceal identities and amounts. Match the cord to the standard’s seam.'],[cast[j] for j in (4,7,5)],'Tavern access, preceding Crown result and market recheck. Retrospective dialogue only. Do not infer when the prices were set or why they differ.')
 if n==25:
  for c,g in itertools.product([8,12],[3,6]):
   l,r=20-c,9-g
   first={8:'Byars stopped at the first chair. He tucked the belt under his arm to straighten the towel.',12:'Duckhook stopped at the first chair and read the slope of the deck all the way down to the water.'}[l]
   second={3:'Hollingshead tipped his shades up. “Who’s winning?”',6:'One of Pitts’s heads studied the jack. The other two turned to Babb. “Who’s winning?”'}[r]
   add(28,f'LB-C-W{c}-W{g}','Till Supper','16:30',[
   'The two who’d lost found Whipple waiting.',first,second,'Look shut the book. “Depends who’s measuring.” Babb let the cord go slack.',
   'Whipple slid the two chairs together. “Merry Christmas, boys.”'],[
   '50 mm after separate shore reception and check-in. '+{8:'Byars in gold-edged black hood, eyes gold. Keep the belt in his custody, the burger towel on his own chair. Leave the second seat free.',12:'White duck in bucket hat, orange bill low over the holly towel. Follow his sightline along the boards. Ball marker stays with him.'}[l],
   '40 mm after the other check-in. '+{3:'Hollingshead tips his shades above the handlebar. Open terry robe, split trunks and tiny gold plunger on the towel.',6:'Pitts holds the rock parasol with one hand. Three distinct necks on one torso above emerald suncloth, two arms and two human-shaped legs.'}[r],
   '28 mm reverse of the morning. Both newcomers remain standing at the two seats. Whipple slides the chairs in. Look shuts the ledger under one palm. Babb lets the cord fall slack beside the jack. The other five lean in. Cut on the two chair backs to the championship rails.'],cast+[names[l],names[r]],'BOTH certified losers only. Independent reception, security, lodge check-in, clothing change and terrace clearance for each. No claim of travel order.')
   pages[-1].update(winners=[c,g],arrivals=[l,r])
for p in pages:
 if p["slot"]==26:
  p['exact_static_copy'][2:]=['Word of both scores reached the Beach. Look kept his pencil in the air.', '“By how many?”', 'Babb sighed. “You want the difference or the total?” Look held up two fingers.']
 if p['slot'] in (4,5,6,15,26,28):
  p['direction_note']={
   4:'The final entry means last in listing order. Use the threshold as a page turn. No bettor identity or bet-placement time.',
   5:'From 20.0 on the previous page to 42.86 in the November recollection to 13 on the jersey. Keep the camera still until the jersey clears the timber. Only the jersey hangs there.',
   6:'The glance back costs him the first move. Hold the blade an inch above the brim. Let “Keep the receipt” land on the recoil. No wager graphic over the fight.',
   15:'Read both entries along the string. Show four open slips. Hold 311½ still as the forecast crosses back above it. Hold on the pencil before cutting to the Grove seam.',
   26:'Keep the Beach voice in narration over the separate official record. The official score settles advancement. Together means the total. Apart means the margin. No payout implied.',
   28:'Look closes the cover, not the market. Keep the last word with Whipple. No requirement that either arrival lost a wager.'}[p['slot']]
import png_review
png_review.apply(pages)
overrides={
 27:['Five missed the playoffs. Three came off the bracket last week. Two more names went down in ink.', 'At Losers Beach you could get a towel, a chair and advice from every man who’d arrived before you. The towel was optional.'],
 29:['Two chairs scraped together on the terrace. On the championship line, the two names stood at opposite ends.', 'For the first time since draft night, each man had only one lineup left to worry about besides his own.'],
 30:['At the last light of Christmas weekend, the mist took the steps first. Then the trees. For a little while you could still make out the two gates.', 'By dark, you had to know where to look.']}
for p in pages:
 n=p['slot']
 if n in overrides:p['exact_static_copy'][2:]=overrides[n]
 extra={'R2-P007':(0,'In the protected gallery, a neighbor catches a leaning fan by the collar. Both lean forward on the next beat.'),
 'R2-P012-W8':(2,'Keep the gap between his lowered blade and the loose putter in focus.'),
 'R2-P012-W12':(2,'Read the friendly nod before the bill opens. Keep the pointing hand clear of the putter.'),
 'R2-P013-W8':(0,'Duckhook straightens the same brim the sword nearly took.'),
 'R2-P013-W12':(0,'Byars checks the belt by touch without looking down.'),
 'R2-P022-W3':(1,'Hollingshead shifts his weight off his palm. The plunger stays behind as he reaches.'),
 'R2-P022-W6':(1,'Three gazes converge on the pole only when the trident is down.'),
 'R2-P023-W3':(0,'All three heads follow the same lifted cloth from below.'),
 'R2-P023-W6':(0,'Hollingshead tips his chin until the cloth reflects in his shades.')}
 if p['id'] in extra:
  k,t=extra[p['id']]
  p['shots'][k]['direction']+=' '+t
 if n==16:
  p['exact_static_copy'][2:4]=['A year ago Hollingshead finished 4–10. In 2023 Pitts went 1–13.', 'Now the league’s leading scorer stood under the Christmas standard with a golden plunger. Across the clearing, three heads tilted at once.']
 if n==24:
  p['exact_static_copy'][2:]=(['The semifinal was over before Hollingshead touched the cloth. He laid the plunger down. Then the highest scorer in the league put both hands on the pole.', 'This time Pitts had to look up.'] if p['id'].endswith('W3') else ['The semifinal was over. So was the argument about those 397.17 points. Pitts put down the trident and raised the standard.', 'For once, all three heads were looking in the same direction.'])
 if n==30:
  p['shots'][0]['direction']='Editorial silhouettes of stone steps and forest dissolve into sea mist in separate fields. No shared geography.'
  p['shots'][1]['direction']='Two empty graphic gate shapes briefly emerge in negative space. No literal Last Field or journey.'
import sunday
sunday.apply(pages)
import night
night.apply(pages)
for p in pages:
 if p['id']=='R2-P012-W8':
  p['exact_static_copy']=[line.replace('spent chasing the same man','spent chasing Purdy') for line in p['exact_static_copy']]
authority=json.loads(P("editorial-authorization.json").read_text())
assert authority["scope"]=="FICTION_ONLY" and authority["edition"]=="Week 16.2"
assert authority["official_draw_selected"] is None and authority["active_location_id"] is None
assert not any(authority[k] for k in ("event_admission","render_authorized","release_eligible"))
for page in pages:
 for a in authority["assignments"]:
  if a['positions'][0]<=page['slot']<=a['positions'][1]:
   page['editorial_only']={'challenge_id':a['challenge_id'],'candidate_venue':a['venue'],'scope':'FICTION_ONLY'}
import combat
combat.apply(pages)
import entertainment
entertainment.apply(pages)
paths={}
for c,g in itertools.product([8,12],[3,6]):
 def take(p):
  if 'winners' in p:return p['winners']==[c,g]
  if '-W' in p['id']:return int(p['id'].split('-W')[1])==(c if p['slot']<15 else g)
  return True
 paths[f'W{c}-W{g}']=[p['id'] for p in pages if take(p)]
save('contract.json',dict(edition='The Island Narrows',week=16,season=2026,reader_count=30,treatment_count=len(pages),parent_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),gate_states={**base['gate_states'],'challenge_shortlist_review':'COMMISSIONER_APPROVED_WEEK_16_2_FICTION_ONLY','editorial_venue_context':'DRAFT_CONTEXT_ONLY'},selection=None,render_authorized=False,release_eligible=False,paths=paths,pages=pages))
md=['''# The Island Narrows · Round 2 Playoffs
[Entertainment summit](ENTERTAINMENT.md) · [Technical checkpoint](REGRADE.md) · [Combat rehearsal](COMBAT.md) · [Current fictional challenge decisions](AUTHORITY.md) · [Week 15 drift audit](DRIFT.md) · [Current gate review](GATES.md) · [Lettered studies](wall.svg) · [Silent studies](silent.svg)

[Sunday scoring checkpoint](SUNDAY.md) · [Reference mounts](mounts.md) · [Inklings](ink.md) · [Anatomy](anatomy.md) · [Environment](environment.md)

[All 37 rehearsal sheets](DIRECTION.md) · [Silhouette test](isolation.svg)

**Week 16.2 · single 30-folio production manuscript and cinematic drawing index · 27 December 2026**

Read in position order. Choose one treatment per position only after certification. All four paths remain open. Position numbers and immutable study IDs are production metadata, never printed. Each path has 88 shots. [Contract](contract.json) · [Tests](qa.json) · [Week 10 and season sources](../studies/SEASON.md) · [Costume register](../../../LOSERS_BEACH_WARDROBE_2026.json).

The drawing IDs retain the original source numbering. P005–006 carry The Cross of Thirteen. P013 carries the Duckhook line only on his winning route. P014 and P025 require certified results. P026–030 require both. P028 additionally requires two individually cleared admissions. Dialogue and the island clock are fictional. No branch selection, render, release or merge. [PNG grades and acceptance tests](PNG_REVIEW.md). The current position notes supersede older layout directions in the linked studies.

|Position|Title|Editable board and condition|
|---|---|---|''']
for p in pages:
 id=p['id']
 hint=''
 if 'arrivals' in p:hint=' · arrivals '+ ' and '.join(names[i] for i in p['arrivals'])
 elif '-W' in id:hint=' · if '+names[int(id.split('-W')[1])]+' advances'
 md.append(f"|{p['slot']:02}|{p['title']}|[{id}]({p['board']}){hint}|")
md.append('''
## Direction across the issue

**Wager source pass · 27 December.** Wilson Look’s Round 2 listing supplied by the commissioner. The original video stays private. At 00:03.64 and 00:07.27 the two Heist entries show matching legs and distinct prices. At 00:12.03 the last row shows the Purdy under. All 18 were marked open in the recording. No claim about actual acceptance time, settlement or the reason for the different prices. The cord, dialogue and chair business are invented. Earlier study IDs remain unchanged. Story time runs 10:05 to 16:30 between the chair beats.

The Inklings pass carries one joke through three cuts. A shortage of chairs becomes an argument over inches, then an act of hospitality. The Look Book gives the gallery’s later question about margin a reason. The eight have their own game to finish when the two arrive. No telecast, betting result or named bettor is implied.

|Specialty|Production direction|
|---|---|
|Production design|Candidate dining terrace, common tavern, same terrace. Keep the two open spaces on the seaward side. No new premises.|
|Environment|Cold sea fog thins over the boards at 10:05. Salt stays on the windward edge. By 16:30 the dunes disappear first.|
|Morphology and effects|Keep Mitchell quadrupedal, Welty elemental and Zeek feline. Look has one gorilla upper body and four equine legs. Pitts has three heads, two arms and two legs.|
|Costume and gear|Carry the same towel, shades and cooler across cuts. Sand in cuffs survives the tavern visit. Resort changes happen after check-in. No combat kit transfers.|
|Character performance|Whipple spots the shortage before Jake. Look watches Babb’s fingers. Give the newcomers the last question.|
|Action staging|Use the bocce cord as a sightline. Keep paws and hooves clear of the jack. No contact with an arena or participant.|
|Pose and silhouette|Introduce the eight in groups of three, three and two. Give the two newcomers opposite edges in the last wide. The retriever is a companion.|
|Camera|Low wide to hand detail to profile. Follow paper to cloth into the Grove. Reverse the morning view for the welcome.|
|VFX and pipeline|Bake occlusion beneath feet and furniture. Preserve weave, wet grain, fur and feather edges. Hold native likeness and phone proof.|
|Color finishing|Silver morning fill from the water. Warm reflected wood under the ledger at 14:55. Indigo shadows under the seats by 16:30. Avoid global glow.|
|Editorial rhythm|Hold the pause before “That’s your end.” Reprise the cord after Ten Out, Two In. Cut from the chairs to two bare championship rails.|
|Sound and motion|Towel snap, pencil scratch, chair feet scraping boards. Convey each through the physical gesture. No audio track.|

**Check-in continuity.** Shoreward reception, security and lodge check-in remain separate permissions. P028 cuts to the first encounter after both clearances. Ten eligible teams do not establish ten physical admissions. No transit time or travel route is asserted. Hold when evidence is absent. Refresh Flaim and EdgeOS before Fact Lock.

**Reader copy.** Use the common ROUND 2 PLAYOFFS header. Keep type out of the hands, bill, cord and eyes. For P004 reserve the upper fog and lower boards, P015 the matte paper margin, P028 the negative space between the newcomers. The studies are schematic. Source ledger and drawing numbers inside the inherited material remain stable.
''')
for p in pages:
 id=p['id']
 md.append(f"\n## P{p['slot']:03} · {p['title']}\n\n[{id} · drawing]({p['board']})\n")
 md.append('*Sunday rehearsal · nonprinting · '+p['sunday']+'*\n')
 md.append(f"*[Entertainment direction](ENTERTAINMENT.md#p{p['slot']:03}) · {p['entertainment']['story']}*\n")
 if 'direction_note' in p:md.append('*Nonprinting direction · '+p['direction_note']+'*\n')
 md.append(f"[Portrait study](portrait/{id}.svg) · [Performance and continuity](DIRECTION.md#{id.lower()})\n")
 if 'editorial_only' in p:
  md.append('<details><summary>Combat rehearsal · nonprinting</summary>\n\n'+'\n'.join('- '+q['beat_id']+' — '+q['combat_direction'] for q in p['shots'])+'\n\n</details>\n')
 md.append('*PNG composition · '+p['time']+' · '+p['png_plan']['composition']+'*\n')
 if p['slot']==24:
  md.append('**Hold until certified Grove result.**\n')
  md.append('\n\n'.join(p['exact_static_copy'][2:]))
  md.append('\n'+ '\n'.join('- '+q['beat_id']+' — '+q['direction'] for q in p['shots']))
 elif p['slot'] in (26,27,29,30):
  md.append('\n\n'.join(p['exact_static_copy'][2:]))
  md.append('\n**Hold until both certified results.**\n')
  md.append('\n'.join('- '+q['beat_id']+' — '+q['direction'] for q in p['shots']))
 elif 'source_slot' in p:
  s=old.split('## '+id+' — ')[1].split('\n',1)[1].split('\n## ')[0]
  if 'editorial_only' in p or p['slot'] in (1,2,3):
   old16=next(x for x in json.loads(src.read_text())['pages'] if x['id']==id)
   for i in range(2,len(p['exact_static_copy'])):s=s.replace(old16['exact_static_copy'][i],p['exact_static_copy'][i])
   s=re.sub(r'\*Copyfit:.*?\*', '*Revised copy measured in the current portrait study. Final artwork proof held.*',s)
   s=re.sub(r'\[Editable previsualization\].*', '',s)
  s=re.sub(r'\*Copyfit:.*?\*', '*Editable type measured. Final artwork proof held.*',s)
  for shot in p['shots']:
   original=next(x for x in json.loads(src.read_text())['pages'] if x['id']==id)
   prior=next(q['direction'] for q in original['shots'] if q['beat_id']==shot['beat_id'])
   s=s.replace(prior,shot['direction'])
  md.append(s.replace('(visual-preflight/','(../visual-preflight/'))
 else:
  md.append('**Production hold · '+p['time']+' · '+p['gate']+'**\n')
  md.append('\n\n'.join(p['exact_static_copy'][2:]))
  md.append('\n![Blocking study]('+p['board']+')\n')
  md.append('\n'.join('- '+q['beat_id']+' — '+q['direction'] for q in p['shots']))
P('README.md').write_text('\n'.join(md))
