"""Fiction and silent acting only. Keep score records and branch gates untouched."""
from pathlib import Path
import json

lines={
 1:{3:'Four men left. Two get a shot at the title. One gets the group chat until September.'},
 2:{2:'At 2–3, Duckhook, Hollingshead and Pitts could’ve booked a group rate at the Beach. Byars went from 0–2 to a bye.',3:'Seven straight for Hollingshead. Five for Pitts. One of them checks in tonight.'},
 3:{2:'Duckhook sent the Chins to the Beach. Hollingshead sent the Red Leopards. Byars had the week off.',3:'Pitts evicted Wilson Look. Look took the house with him, tucked under one arm.'},
 7:{2:'Duckhook got 19.42 from Anthony Richardson Sr. All he needed from Byars was an inch. He found it under the king’s elbow.'},
 8:{2:'Jaxon Smith-Njigba and Chuba Hubbard gave Byars 49.70. He drove Duckhook back. A man in the gallery caught his neighbor by the collar. On the next lean the rescuer was out in front.'},
 9:{2:'Byars beat him by 81.09 in November. Over fourteen weeks the difference was 53.67. “You’ve been living off that one Sunday,” Duckhook said.'},
 12:{2:'The man with a fistful of collar opened his mouth. Duckhook adjusted his grip. The leather squeaked. Everybody heard it.'},
 15:{2:'Earlier at the tavern. Four parlays trailing. Two Heists. Same picks, different prices.',4:'“Both favorites cover, Purdy stays under, you could get last week back.”'},
 17:{3:'“The book gave you twenty-two and a half,” somebody called. “See if the rest are on the back of that map.” One head checked.'},
 19:{2:'Ladd McConkey gave Pitts 10.20. Hollingshead gave him a shoulder’s width. Pitts took it. The golden cup stayed high. The man under it went down on one knee.'},
 20:{2:'Sean Tucker could get him 25.90. He couldn’t get him off that knee. Hollingshead dug into the mud and came up shoulder first. A bright scratch opened in the gold on Pitts’s chest.'},
 21:{2:'Allen, McMillan and Tucker had given Hollingshead 83.14. One head watched the cup. One watched his boots. The one he should’ve worried about hadn’t moved.'},
 22:{2:'A square of red slid across Hollingshead’s shades. He looked up.'},
 26:{2:'Back at the Beach, Look heard the names. His pencil never touched the page.',3:'“By how many?”',4:'Babb sighed. “You want the difference or the total?” Look held up two fingers.'},
 27:{3:'At Losers Beach the towel was optional. The first three opinions about your flex were complimentary.'},
 30:{2:'At last light the mist took the steps, then the trees. For a minute you could still see both gates.',3:'You could hear the argument from the Beach long after that.'}
}
def apply(pages):
 cards=json.loads(Path('entertainment.json').read_text())
 for p in pages:
  n=p['slot']
  for index,line in lines.get(n,{}).items():p['exact_static_copy'][index]=line
  if n==24:
   p['exact_static_copy'][2:]=['Hollingshead turned the fork aside and held the marker. Both tools settled in the mud. The arbiter signaled. The semifinal was over. Hollingshead raised the flag.', 'For once, all three heads looked up to him.'] if p['id'].endswith('W3') else ['Pitts slipped past the cup and held the marker. Both tools lay still. At the arbiter’s signal the semifinal was over.', 'For once all three heads agreed. Up went the standard.']
  p['entertainment']=cards[str(n)].copy()
  if n==28:
   p['entertainment']['business']=('Byars smooths the burger towel, belt under his arm.' if 8 in p['arrivals'] else 'Duckhook reads the slope past the chair, bill low.')+(' Pitts assigns one head to the jack and two to Babb.' if 6 in p['arrivals'] else ' Hollingshead tips his shades up to inspect the disputed distance.')
  if n==1:p['entertainment']['story']='Give the winner the group chat. On P029 the other ten get a vote on whose voice they can stand. P030 lets them argue.'
