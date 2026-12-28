"""Source review only. No raster output."""
from pathlib import Path
import re,statistics
grades={
'Rhythm':[9,9,8,9,9,9,7,7,8,8,9,7,9,8,9,8,8,7,7,8,7,8,8,8,8,8,8,9,7,8],
'Performance':[8,7,7,9,9,9,8,7,7,8,9,7,9,8,9,8,7,7,7,8,9,7,8,8,7,7,6,9,6,6],
'Action':[8,7,7,8,8,9,8,6,7,8,7,6,8,7,8,8,6,7,7,8,8,6,6,8,7,7,7,8,7,7],
'Sound/motion':[8,7,7,9,8,9,8,8,6,8,7,8,9,6,9,7,6,8,7,8,7,8,9,8,6,8,7,9,6,7],
'Camera':[7,6,6,7,7,6,6,6,6,7,6,7,6,6,7,7,6,6,6,7,7,6,6,6,6,6,5,7,5,6],
'Design':[4,6,6,3,5,4,4,4,4,4,4,4,4,4,3,4,4,4,4,4,4,4,4,4,4,4,6,3,6,4],
'Morphology':[6,8,7,4,5,6,6,6,6,6,6,5,5,6,4,6,6,6,6,6,6,6,6,5,6,6,8,4,8,8],
'Costume':[6,8,7,4,5,6,6,6,6,6,6,6,5,6,5,5,6,6,6,6,6,6,6,5,6,6,8,4,8,8],
'Pose':[6,7,7,4,5,5,5,5,5,5,5,5,5,6,4,6,5,5,5,5,5,5,5,5,6,5,8,4,8,7],
'Pipeline':[5,6,6,5,5,5,5,5,5,5,5,5,4,5,6,5,6,5,5,5,4,5,5,4,5,5,6,4,6,6],
'Color':[6,6,5,6,6,5,5,5,5,5,5,6,5,5,6,6,5,5,5,5,5,5,6,5,5,6,5,6,5,6],
'Environment':[6,6,5,6,6,5,5,6,5,5,6,5,5,5,6,6,6,5,5,5,5,6,6,5,5,6,6,6,6,6]}
notes="""Cover | One 35 mm tableau. Separate cold carved stone and green cloth through mist. Set the masthead in open sky. Keep all four silhouettes equally weighted.
28 | Let the two reliefs occupy the upper half. Set the seeds on parallel rails below. Preserve full names and equal space for both contenders.
18 | Quarterfinals occupy the lead panel. Match the edge of the receipts to separate equipment details. Do not suggest a shared room.
33 | Low terrace wide, cord at eye level, then clear deck. Preserve the two empty chair widths. Set the Purdy threshold on a line of its own above the towel snap.
05 | Receipts in three matte lines above the hero approach. Keep a hand wrapped around the timber and a free lane for the club. Red fabric must read against silver stone.
06 | Cut from the backward glance to a level 50 mm bind, then the bill. Keep the hat brim clear of the type and show the crease after recoil.
07 | Frame the sidestep from the outside hip at 40 mm. Follow the club through open air and land on the new foot position. Leave the caption on still stone.
33 | High gallery view. Catch the collar pull behind the rail before contact, both spectators leaning at contact. Keep the clash on level ground. Let the crooked hat carry the exit.
18 | Score difference in a quiet inset. Hold a 65 mm over-guard view until Byars gives ground. Keep his belt and both heels visible in the recovery.
34 | Drop to knee height. Carry the 0.40 history in type only. Let stone grit press through the cloth at the weight-bearing knee.
05 | Reveal scale in a 24 mm vertical master. Let the blade break the stair diagonal only on the level landing. Preserve the empty edge around the fighters.
Book | Let a 90 mm double grip open the page. Breath fades in the pause. End on two upright bodies in equal light before either branch.
07 | Mirror the entrance angle without repeating its scale. Hold both faces in the last frame. Reserve the lower margin for the branch line.
18 | Establish both contenders, move closer to the defeated contender and grounded equipment, then give the official result a separate matte panel. Preserve two decimals.
Book | Cord crosses both entries at table height. A raking window reflection picks up the paper grain. Set the three common legs once under the paired title.
33 | Use a deep 28 mm forest view with separate light between three heads. Lead toward the unclaimed cloth. Drop the title into the unlit canopy.
28 | Keep 397.17 and 6.10 in different rows. Let a low eye-line past the markers explain the angle. Keep the public line out of the history strip.
05 | A 35 mm side master shows the distance between the grips. Push the first shaft contact into the center frame. Keep tips outside the faces.
06 | Compress the shoulder line from a 65 mm side angle. End on the planted foot rather than another frontal guard. Leave type on undisturbed earth.
07 | Start with soil pushed up around the palm. Track the rising shoulder to the scuff in the breastplate. Preserve that scuff through the verdict.
33 | Three reactions in one 45 mm view. Outer heads read the shaft and feet. Center head watches the gap between plunger and feet. Keep two hands and both legs visible.
05 | Reopen to a 24 mm clearing view. Show the gap to the fabric before closing the bind. Leave the untouched cloth in sharp silhouette.
34 | Frame the silent standard above two exhausted profiles. Hold a narrow cool edge on each tool. Do not move the cloth to suggest a winner.
07 | Show both tools grounded before the free hand closes around the pole. Hold a clean gap between the pole and the losing silhouette.
18 | Ground-level recovery leads to the public result. Keep the tool and winner in separate planes. Leave scores unpopulated until certification.
33 | Gallery gestures and canopy reactions use distinct backgrounds. Cut to the official record. Set the Beach question as narration outside that record. No communications device.
28 | Compose five, three and two as successive ink weights on one ledger surface. Keep ten full names legible with a separate last pair. No arrival claim.
34 | Match the opening angle in blue hour. Two chairs replace bare boards. Keep the eight returning figures in two depth planes. Hold the welcome below the hands.
33 | Cut the paired chair backs into two narrow title rails. Let a single open championship line occupy the lower half. No trophy or champion.
Book | Dissolve the rails into two empty gate shapes in fog. End on a single cold field of type with no third bracket, place name or human figure.""".splitlines()
def apply(pages):
 clocks=dict(re.findall(r'\| \[([^]]+)\]\([^)]*\) \| (\d\d:\d\d)',Path('../studies/SEASON.md').read_text()))
 assert len(notes)==30 and all(len(v)==30 for v in grades.values())
 report=['''# The Island Narrows · PNG production review
27 December 2026 · [Single reader](README.md) · [Test evidence](qa.json)

Three independent AI review groups applied four disciplines each and then rechecked against the PNG references. These are advisory scores on the incoming dcbf5bb source. The columns preserve the critique before corrections. No automatic grade increases for written instructions. No finished semifinal PNG has been produced or scored.

The first six columns of marks measure page construction. The next six measure how much evidence the boards provide for a successful render. Each is an equal-weight mean. 1 means absent, 5 a schematic, 8 a strong executable plan and 10 a demonstrated match. Alternate paths share a conservative position score. On pages without characters the anatomy marks concern respecting exclusions.

## Direct Week 10 PNG references
Seven 1080 × 1920 images, a 741 × 1281 montage and a 992 × 1586 cover reference. 05–07 are the named cinematic reattempts, not a final edition certification. 18 is Why the Board Moved. 28 is Official Standings. 33 is The Crossing Narrows. 34 is The Weather Is Coming Home. Book means Pittsy’s Book Closed Again. Cover means The Ceiling Breaks. Only technique transfers. Keep the postseason header, no visible folio numbers, the single cover image and multiple shots elsewhere.

## Independent marks out of ten
''','|Position|'+'|'.join(grades)+'|Build|Render readiness|','|---|'+'---|'*14]
 means=[]
 for n,vals in enumerate(zip(*grades.values()),1):
  a,b=statistics.mean(vals[:6]),statistics.mean(vals[6:])
  means.append((a,b))
  report.append('|%03d|'%n+'|'.join(map(str,vals))+f'|{a:.1f}|{b:.1f}|')
 report+=['','**Issue averages** · %.2f construction · %.2f render readiness'%tuple(map(statistics.mean,zip(*means))),'','## Current shot and type direction','', '|Position|Island time|Week 10 PNG|Required composition|','|---|---|---|---|']
 for p in pages:
  n=p['slot']
  if 'source_slot' in p:p['time']=clocks[p['id']]
  ref,note=notes[n-1].split(' | ')
  p['png_plan']=dict(reference=ref,composition=note,native=[1080,1920],proof_width=390,status='HELD')
  if 'winners' not in p and p['id'].endswith(('-W8','-W3')) or n not in (13,14,24,25,28) or p.get('winners')==[8,3]:
   report.append(f"|{n:03}|{p['time']}|{ref}|{note}|")
 report+=['','## Unresolved acceptance tests','', 'One PNG per selected position. Reject unmounted likeness, wrong attire, floating grips, missing hoof shadows, duplicated fingers, illegible type, a guessed score or an unapproved viewpoint. Check native size and 390 px. Require credible material response and consistent key direction across shot changes. Lighting in the instructions is intent only. Keep fixture, draw, contact, route, Beach check-in, final scores and all manual approvals open. The PNG evidence does not authorize rendering.']
 Path('PNG_REVIEW.md').write_text('\n'.join(report)+'\n')
