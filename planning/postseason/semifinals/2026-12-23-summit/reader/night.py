"""Retain the Sunday timeline. No certified field is written."""
import json
from pathlib import Path
def apply(pages):
 teams=json.loads(Path('night.json').read_text())['teams']
 for t in teams.values():
  assert t['result']=='UNDECIDED' and len(t['starters'])==10 and round(sum(t['starters'].values()),2)==t['score']
 assert round(sum(teams[k]['projection'] for k in ('8','12')),2)==319.99
 assert teams['8']['starters']['Brock Purdy']==2.84
 for p in pages:
  n=p['slot']
  cp=p['exact_static_copy']
  if n==5:
   cp[2:5]=['Purdy put up 41.10 against Duckhook last December. In November he gave Byars 42.86. This Sunday, 2.84.', '“Purdy crucified me last year,” Duckhook said. “So this year he crucified himself.”', 'Byars studied the jersey. “My savior killed me.”']
   p['sunday']='Image A. Play the first line under the load. Let the timber land before Byars answers. His line concerns the quarterback. No concession. Only the empty PURDY 13 jersey is on the cross.'
   p['direction_note']='The 2025 semifinal was decided by 0.40. Purdy started for The Immortal. Keep that history separate from the Week 10 cake and the current 2.84.'
  if n==6:
   cp[2]='“Byars’ savior has forsaken him,” Duckhook told the gallery. He looked back at Thirteen. Steel rang an inch above his brim.'
   p['sunday']='Image A. Byars answers the boast with his sword. Catch it above the hat, hold one breath, then let the Christmas exchange land.'
  if n==15:
   cp[-1]='Crown 311½ · 8:40 PM CT 310.37 → 9:03 PM CT 319.99 · Projections'
   p['sunday']='At 9:03 PM CT Cam Little had 12.00, up ten since 8:34. Actual total 270.26. Projection 319.99, back above 311½. All four parlays still trailed. Babb’s end shakes. No house settlement.'
