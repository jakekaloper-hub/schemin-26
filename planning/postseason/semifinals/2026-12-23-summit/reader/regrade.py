import json
from pathlib import Path
from statistics import mean

def run():
 def load(name):return json.loads(Path(name+'.json').read_text())
 d=load('independent-review')
 pages=load('contract')['pages']
 live=load('regrade-refresh')
 for t in live['teams']:
  assert len(t['starters'])==10 and round(sum(x[1] for x in t['starters']),2)==t['points']
 for r in d.values():
  for rows in r.values():
   assert [x['slot'] for x in rows]==list(range(1,31))
   assert all(0<=x['score']<=10 and x['note'] for x in rows)
 def marks(i,phase='after'):return [x[phase][i]['score'] for x in d.values()]
 def avg(phase):return [mean(a) for a in zip(*(marks(i,phase) for i in range(30)))]
 n=sum(min(marks(i))>=9 for i in range(30))
 intro=f"""# The Island Narrows · independent review

**{n}/30 cleared the three rehearsal checks at 9 or above. Rendering held.** [Read in sequence](README.md) · [Direction](DIRECTION.md) · [Review records](independent-review.json)

## Would the ten eliminated owners stay?

The best reason to stay is Whipple counting two chairs nobody needs yet. Read P004 and P028 together. The same man who made the joke makes room for the losers. Leave the welcome alone. The funniest Crown beat belongs to the actual exchange between Byars and Wilson. Let “My savior killed me” sit without another caption. Keep the four-tenths laugh exclusive to a Duckhook win.

The danger is the restart after the first result. A second run of statistics asks the reader to start over. The new Grove sequence gives Hollingshead a cheap shot at all three heads, lets the gallery heckle Pitts about the map and answers the plunger bell with a small “Amen.” Play the last line straight. P022 drops the recap so the glance at the flag can cost him. P029 gives the ten a different argument from the advice joke on P027. P030 lets the island go quiet.

The first four pages still spend two spreads on background before the chairs. The phone test should ask what a reader remembers from the opening, where they first skipped and which line they would send unsolicited. If they skip the bracket, keep the matchups visible and trim the history before adding another set piece. No league audience test was conducted. These are editorial predictions.

## Evidence and limits

Three independent AI reviews grouped twelve production disciplines and the Inklings editorial perspective. Editorial covers performance, editing, motion and still selection. Physical covers character, costume, effects and stunt poses. Camera covers production design, environment, color and compositing. Nine accessible Week 10 reference PNGs include a montage. The complete Week 10 reader was unavailable. Week 15 supplied 12 opening and 33 Round 1 references. [Character evidence](DRIFT.md) · [Reference index](week15-sources.json)

Thirty positions, 37 treatments, four unselected 88-shot routes. Each position has one score per review. Compare original and corrected studies below. P007 received a final wording clarification on Richardson’s points after the review. The three marks measure preproduction only. Protect the glove on P007, the muzzle and spike on P019, the moving frame around the fixed marker on P024 and the towel gap on P028 at full size.

## Live checkpoint

[Flaim and EdgeOS record](regrade-refresh.json) · {live['as_of']}. Both matches undecided. P015 and P017 retain their earlier timestamps. EdgeOS reconciled 36 scenarios for 18 open tickets. No settlement. Recheck before Fact Lock.

|Team ID|Live|Projected|
|---|---:|---:|
"""
 for t in live['teams']:intro+=f"|{t['team']}|{t['points']:.2f}|{t['projection']:.2f}|\n"
 intro+="""
Fiction permission only. No official draw, live venue authorization, result selection, finished likeness, final typography or audience approval. Publication, archive and merge remain held.

## Position grades

|Position|Editorial|Physical|Camera|Mean|Studies|
|---|---:|---:|---:|---:|---|
"""
 notes=[]
 for i in range(30):
  links=' · '.join(f'[{k}](portrait/{k}.svg)' for k in [p['id'] for p in pages if p['slot']==i+1])
  def row(numbers):return '|'.join(f'{v:.2f}' for v in numbers+[mean(numbers)])
  intro+=f'|P{i+1:03}|{row(marks(i))}|{links}|\n'
  notes.append(f'### P{i+1:03}\n')
  for key,r in d.items():
   a,b=r['before'][i],r['after'][i]
   notes.append(f"**{key.title()} · {a['score']} → {b['score']}**  \nBefore — {a['note']}  \nAfter — {b['note']}\n")
 for phase in ('before','after'):intro+=f'|{phase.title()}|{row(avg(phase))}| |\n'
 Path('REGRADE.md').write_text(intro+'\n## Evidence by position\n\n'+'\n'.join(notes))
 Path('scores.md').write_text('# Rehearsal grades\n\n[Current independent evidence and position table](REGRADE.md)\n')
 print(intro.splitlines()[-2:],n)
if __name__=='__main__':run()
