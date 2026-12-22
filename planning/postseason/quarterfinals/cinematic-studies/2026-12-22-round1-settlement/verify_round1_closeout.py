"""Verify candidate naming, selected folio coverage and submitted settlement; no rendering."""
import hashlib,json,importlib.util,sys
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[5]
D=Path(__file__).resolve().parent
A=D.parent/'2026-12-22-advisory'
def read(p):return json.loads(p.read_text())
def digest(p):
 b=p.read_bytes();return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def check_pin(pin):assert digest(ROOT/pin['path'])==pin['sha'],pin
def main():
 source=read(A/'RESULT_SOURCE.json');selection=read(A/'READER_SELECTION.json');orig=read(A/'ADVISORY_LEDGER.json')
 copy=read(D/'READER_COPY_OVERRIDE.json');book=read(D/'LOOK_BOOK_SETTLEMENT.json')
 check_pin(copy['source_selection']);check_pin(book['league_results'])
 assert not copy['render_authorized'] and not book['render_authorized'] and not copy['active_generation_queue']
 assert copy['reader_edition_label']=='ROUND 1 PLAYOFFS'
 assert [r['treatment_id'] for r in copy['treatments']]==selection['reader_selected_ids'] and len(copy['treatments'])==30
 gate_path=ROOT/'planning/postseason/quarterfinals/verify_w15_2_playoff_native_and_visible_copy.py'
 spec=importlib.util.spec_from_file_location('gate',gate_path);gate=importlib.util.module_from_spec(spec);spec.loader.exec_module(gate)
 by_id={r['id']:r for r in orig['treatments']}
 for r in copy['treatments']:
  tid=r['treatment_id'];src=by_id[tid]['source_exact_copy'];allowed=r['allowed_ordered_visible_strings_static']
  assert r['source_exact_copy']==src
  assert gate.visible_copy_report(allowed)['checks_passed'],tid
  if tid=='P001':
   assert [s if s!='PLAYOFF ISLAND · ROUND ONE' else 'ROUND 1 PLAYOFFS' for s in src]==allowed
   check_pin(r['drawing_source'])
   old=ET.parse(ROOT/by_id[tid]['successor']['path']);new=ET.parse(ROOT/r['drawing_source']['path'])
   assert old.getroot().attrib==new.getroot().attrib
   assert len(list(old.iter()))==len(list(new.iter()))
   diffs=[]
   for a,b in zip(old.iter(),new.iter()):
    if a.tag!=b.tag or a.attrib!=b.attrib or a.text!=b.text or a.tail!=b.tail:diffs.append((a,b))
   assert len(diffs)==1 and diffs[0][0].text=='PLAYOFF ISLAND · ROUND ONE' and diffs[0][1].text=='ROUND 1 PLAYOFFS'
  elif tid=='P023':
   assert allowed==src
   check_pin(r['drawing_source'])
   before=ET.parse(ROOT/by_id[tid]['successor']['path']);after=ET.parse(ROOT/r['drawing_source']['path'])
   def texts(x):return [(e.text,e.attrib) for e in x.iter() if e.tag.endswith('}text')]
   assert texts(before)==texts(after) and before.getroot().attrib==after.getroot().attrib
   assert digest(ROOT/r['drawing_source']['path'])!=by_id[tid]['successor']['sha']
  else:
   assert allowed==src and r['drawing_source']==by_id[tid]['successor']
  assert r['scoreproof_source']==selection['scoreproofs'].get(tid)
 for bad in ['15.1','15.2','Week 15.1','Week 15.2','W15.2','W15_1','Playoff 15.2 round','P021-W6','Page 8']:
  assert not gate.visible_copy_report([bad])['checks_passed'],bad
 for good in ['ROUND 1 PLAYOFFS','The Quarterfinals','179.70','15.20','Three arenas. Six contenders. One waiting champion.']:
  assert gate.visible_copy_report([good])['checks_passed'],good
 scores={}
 for m in source['week15']['data']['matchups']:
  if m['away'] is None or m['playoffTierType']!='WINNERS_BRACKET':continue
  h,a=m['home'],m['away'];assert m['winner']=='HOME'
  scores[h['teamId']]=Decimal(str(h['totalPoints']))-Decimal(str(a['totalPoints']))
  scores[a['teamId']]=-scores[h['teamId']]
 for t in book['tickets']:
  for l in t['legs']:
   margin=scores[l['team_id']];assert margin==Decimal(l['final_margin'])
   assert l['result']==('WIN' if margin+Decimal(l['spread'] or 0)>0 else 'LOSS')
  stake=t['wager_cents'];odds=t['american_odds'];won=all(l['result']=='WIN' for l in t['legs'])
  expected=Decimal(stake)*odds/100 if won and odds>0 else Decimal(stake)*100/(-odds) if won else -stake
  assert t['result']==('WIN' if won else 'LOSS') and t['net_profit_cents']==expected and t['gross_payout_cents']==stake+expected
 assert sum(t['wager_cents'] for t in book['tickets'])==4900
 assert sum(t['gross_payout_cents'] for t in book['tickets'])==12500
 assert book['net_house_cents']==4900-12500
 for n,v in book['net_bettor_groups_cents'].items():
  assert sum(t['net_profit_cents'] for t in book['tickets'] if t['bettor_group']==n)==v
 print('PASS 30/30 selected copy whitelists; one authorized P001 SVG text difference; 29 other texts unchanged; P023 reference-informed art differs; three scoreproof bindings unchanged.')
 print('PASS 9 forbidden-label/identifier cases rejected; 5 valid strings accepted; 4/4 ticket profits and payout totals verified.')
 print('PASS render held. Not image OCR, actual reference mount or publication evidence.')
if __name__=='__main__':main()
