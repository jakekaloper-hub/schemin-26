"""The 20:34 CT cutaway is a historical moment, never a result plate."""
import json
from pathlib import Path
def apply(pages):
 d=json.loads(Path('sunday.json').read_text())
 t=d['teams']
 for side in t.values():
  assert side['result']=='UNDECIDED' and len(side['starters'])==10
  assert round(sum(side['starters'].values()),2)==side['score']
 assert [t[k]['score'] for k in ('12','8','3','6')]==[145.42,114.84,138.74,69.30]
 assert round(t['12']['projection']+t['8']['projection'],2)==311.05
 notes="""Keep four faces equally legible. Give the two trailers, Byars and Pitts, the direct gaze.
Separate the historical seeds from the Sunday amounts. Do not reorder the four portraits by live rank.
Carry the sound of wood on stone across the cut to Look’s pencil. Let the red cloth stay offscreen.
After UNDER 20.0, stop the pencil. Cut to Whipple counting seats before any mark can read as settlement.
Match the upright 1 on the jersey to the ticket rule. Purdy’s 42.86 then and 2.84 now explain the weight. Only the empty jersey hangs.
Use the backward glance as a mistake. Byars still has Smith-Njigba’s 28.30 behind the swing. The blade has consequences.
Richardson’s 19.42 against 2.84 gives the putter credibility. Catch the blade on the shaft, then let the wrists give.
Hold the shoulder contact. Smith-Njigba and Hubbard combine for 49.70. Give Byars enough purchase to move both bodies.
Cut from Shakir’s 24.30 to Duckhook’s planted foot. Measure the retreat against the flat landing seam. No contact on steps.
Match knee heights. The older 0.12 and 0.40 belong here. Save the new fraction for Look’s book.
With Golden 16.50 and Olave 16.90 almost level, build pressure in two near-equal efforts. No extra hit.
At 12:37 the lead was 16.82. At 20:34 it was 30.58. Widen the interval between breaths and leave the bell alone.
Keep the jersey below the stairs. The quarterback gap cannot decide who opens the door.
Reserve the certified Crown figures. Do not promote 145.42 or 114.84 to the result panel.
At 20:40 CT the projected total had fallen from 325.26 to 310.37, only 1.13 below 311½. Actual combined score 260.26. Both favorites covering and Purdy under could erase last week’s loss on either side of the total. No settlement marks.
Start wide on the contested cloth. Hold Pitts upright against the weight of three scorers.
Frame the 22½ allowance beside the Sunday gap of 69.44. The season margin is a separate historical measure.
Allen’s 34.54 supplies the long first drive. Keep Hollingshead’s feet visible through the contact.
McConkey’s 10.20 gives Pitts a credible answer. Keep his three sightlines on one human base.
Tucker’s 25.90 supplies the upward push. Show the support hand leaving the earth only after the hips rise.
McMillan’s 22.70 completes the trio. Let Pitts see the third threat before he can shift his weight.
Pitts gained 1.10 between the 20:31 and 20:34 reads. Let him take up slack. Do not attribute the gain to a specific play.
Contrast the prior 82.78 with 69.30 in progress. Leave the standard audible and the outcome unseen.
The 83.14 trio is pressure, never the deciding play by itself.
Block the 138.74 and 69.30 snapshot from both result variants. Hold the result fields empty.
Return to Look’s hovering pencil. Give the pause to Babb. The spread, total and straight winner are three different questions.
Keep the bracket unfilled. Two paths per matchup remain until both are certified.
Welcome only the two certified arrivals. Let the cord soften as the book shuts. The eight original spectators react to the people before the slips.
Let the finalist spaces carry equal light. No inferred seeding from Allen or the Purdy line.
End on the empty field. Leave the last sound to cloth, with no payout or score call."""
 notes=notes.splitlines()
 assert len(notes)==30
 edits={
 5:{2:'Four tenths last December. Cake in November. That night Brock Purdy put up 42.86 for Byars. This Sunday, 2.84. The cross hadn’t gotten any lighter.'},
 6:{2:'Thirteen stayed at the foot of the stairs. Duckhook looked back. The putter caught Byars’s sword an inch above the white brim.'},
 7:{2:'Anthony Richardson Sr. had given Duckhook 19.42. Purdy had given Byars 2.84. For once it was Byars who had to reconsider the club.'},
 8:{2:'Jaxon Smith-Njigba and Chuba Hubbard had put up 49.70 between them. Byars drove a shoulder into Duckhook. Two men in the gallery leaned with him.'},
 9:{3:'Khalil Shakir gave Duckhook 24.30. The Look Book had asked him for six. Byars gave him one stair.'},
 15:{2:'Four parlays. All four trailing. Two Heists, same picks, different prices.',3:'“Parlay graveyard,” Zeek said.',4:'“Both favorites cover, Purdy stays under, you could get last week back.”',5:'“Then why’s your hand shaking?” Babb asked.',6:'“That’s your end,” Look said.'},
 17:{3:'The Look Book gave Pitts 22½. At 8:34 p.m. Central he trailed by 69.44. He bent to study the angle anyway.'},
 18:{2:'Josh Allen had put 34.54 behind a golden plunger. Pitts braced the trident. The sound was considerably more dignified than the equipment.'},
 19:{2:'Ladd McConkey had given Pitts 10.20. Pitts spent the little room it bought him getting Hollingshead down on one knee.'},
 20:{2:'Sean Tucker gave Hollingshead 25.90. The ground gave him a handhold. He came up close enough to scratch the polish off Pitts’s armor.'},
 21:{2:'Tetairoa McMillan made it 83.14 between him, Allen and Tucker. Pitts had three heads and one pair of hands. One watched the plunger. One watched the feet. One watched the inch between them.'}}
 for p in pages:
  k=p['slot']
  p['sunday']=notes[k-1]
  for i,line in edits.get(k,{}).items():p['exact_static_copy'][i]=line
  if k==15:p['exact_static_copy'].append('8:40 PM CT · Crown projected 310.37 · Line 311½')
  if k in (13,24):
   p['sunday']+=' '+{(13,True):'Let the nod precede the laugh. Point at Byars, never at the jersey.',(13,False):'Byars clears the frame without looking down at Thirteen.',(24,True):'Hollingshead must recover his footing before the claim.',(24,False):'Let Pitts win the last inch, with the deficit remembered.'}[k,p['id'].endswith('W12' if k==13 else 'W3')]
  if k==28:p['sunday']+=' '+('Byars looks past the Purdy slip.' if 8 in p['arrivals'] else 'Duckhook keeps his pointing hand down.')+' '+('Pitts leaves the 22½ unchallenged.' if 6 in p['arrivals'] else 'Hollingshead tips the shades up. No victory gesture.')
