"""Apply the editorial rehearsal to the approved issue without selecting a route."""
from pathlib import Path
import json

def apply(pages):
 cues=json.loads(Path('combat.json').read_text())
 assert set(cues)=={p['id'] for p in pages if 'editorial_only' in p}
 for p in pages:
  k=p['id']
  if k in cues:
   assert len(cues[k])==len(p['shots'])==3
   for shot,cue in zip(p['shots'],cues[k]):
    shot['combat_direction']=cue
  if k in copy:
   for i,line in enumerate(copy[k],2):
    if line:p['exact_static_copy'][i]=line
  if k=='LB-B':p['direction_note']='Earlier at the tavern. The figures beneath the slips are a timestamped projection replay.'
  if k=='R2-P015':p['sunday']='Give both contenders identical maps. Keep the 22½ line separate from the full-season margin and the live deficit.'
  if k=='R2-P023-W3' or k=='R2-P023-W6':
   p['shots'][0]['direction']='Winner steadies the standard with both hands. Both tools remain down. Keep the seated opponent visible.'
  if k=='R2-P012-W8':p['direction_note']='Byars controls the crest boundary. Keep the putter with Duckhook. No response to the fourth knock.'

copy={
'R2-P002':['Five weeks in, Duckhook, Hollingshead and Pitts were all 2–3. Byars had lost his first two and won the next three. By Christmas he’d earned a bye. Duckhook had earned another shot at him.'],
'R2-P003':['Duckhook sent the Chins to the Beach. Hollingshead sent the Red Leopards. Pitts sent D0nkey K0ng, who took the betting business with him.'],
'R2-P004':['A title once turned on 7.43. Last December, 0.40 sent Duckhook home. Purdy put up 41.10 that day, 42.86 for Byars in November and 2.84 this Sunday.'],
'R2-P024':['The Beach got the names first. Look kept his pencil in the air.'],
'R2-P026':[None,'By supper the argument was down to one question. Which of these two could they stand to hear from until September?'],
'R2-P005':['“Byars’ savior has forsaken him,” Duckhook told the gallery. He looked back at Thirteen. The first knock rang an inch above his brim.'],
'R2-P006':['Anthony Richardson Sr. put up 19.42 for Duckhook. Byars turned his shoulder to shut the door. He’d left the bottom half open.', 'The second knock landed low against the king’s armored ribs.'],
'R2-P007':['Jaxon Smith-Njigba and Chuba Hubbard gave Byars 49.70 between them. He drove Duckhook back. A man in the gallery caught his neighbor by the collar. They both leaned in again.'],
'R2-P008':[None,'Khalil Shakir gave Duckhook 24.30. Duckhook was laying six at The Look Book. Byars gave him the length of one boot.'],
'R2-P009':[None,'One knee hit the stone. Then the other man’s did.'],
'R2-P010':['Whipple had asked Duckhook to give the king something to worry about. At the third knock, the king leaned close enough to speak quietly.'],
'R2-P011':['Someone in the gallery drew breath to shout. Duckhook heard the breath. The shout never came. He shifted his glove on the grip. Across the crest, Byars heard the leather squeak.'],
'R2-P012-W8':['Byars held the crest. The putter slipped from Duckhook’s glove and came to rest beside him. A second December spent chasing Purdy ended on the stone.', 'The king had heard the fourth knock. He left the door shut.'],
'R2-P012-W12':['At the fourth knock the sword went wide. Byars settled on one knee, let go and gave Duckhook a little nod. Duckhook kept a straight face for four tenths of a second.'],
'R2-P013-W8':['Byars stepped back to give him room. Duckhook sat on the stone and straightened his hat. He’d finally got something level.'],
'R2-P013-W12':['Byars put a hand to the gold plate on his chest. The belt was still his. The berth belonged to Duckhook.'],
'LB-B':['Earlier at the tavern. Four parlays, all four trailing. Two Heists, same picks, different prices.'],
'R2-P014':[None,'Hollingshead tipped the golden plunger into the light. Three heads squinted. “All three of y’all see that?”'],
'R2-P015':['In November, Hollingshead beat Pitts by 6.10. At 9:31 p.m. Central, Pitts trailed by 66.34.', '“The book gave you twenty-two and a half,” somebody called. “See if the rest are on the back of that map.”'],
'R2-P016':['Josh Allen had put 34.54 behind a golden plunger. When the shafts met, it rang like a church bell. From the gallery came a very small “Amen.”'],
'R2-P017':['Ladd McConkey gave Pitts 10.20. Hollingshead gave him a shoulder’s width. Pitts stepped into it. The golden cup stayed up. Hollingshead went down on one knee.'],
'R2-P018':['The hand that had celebrated Sean Tucker’s 25.90 came up full of mud. Hollingshead drove his shoulder in. A bright scratch opened in the gold on Pitts’s chest.'],
'R2-P019':['Tetairoa McMillan, Allen and Tucker had given Hollingshead 83.14. One head watched the cup. One watched his boots. The middle one watched the gap. That was where the trident shaft went.'],
'R2-P020':['The Christmas standard snapped above his shades. Hollingshead looked up.', 'Pitts had been waiting for him to look up.'],
'R2-P021':['Pitts had scored 82.78 in Week 10. He hadn’t lost since. Hollingshead shook the mud from his grip. They met once more and sprang apart.', 'For a moment the only thing in the grove with any breath left was the flag.'],
'R2-P022-W3':['Hollingshead turned the fork aside and held the marker. He laid down the plunger. The arbiter gave the sign. The semifinal was over before he touched the cloth.', 'As the pole rose, three chins lifted with it.'],
'R2-P022-W6':['Pitts let the cup go wide and stepped into the lane it left him. He held the marker. Both weapons lay in the dirt when the arbiter signaled. The semifinal was over.', 'Two hands raised the standard. All three heads followed it.'],
'R2-P023-W3':['Last December, Hollingshead finished 4–10. This December, he stood with both hands on the pole while the mud dried on one knee.'],
'R2-P023-W6':['Hollingshead tipped his chin. A square of cloth moved in each dark lens. The man who once went 1–13 had another week on the island.']
}
