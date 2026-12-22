"""Verify authorized supplemental reader selection and deterministic copy, not final artwork."""
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as E,importlib.util
D=Path(__file__).resolve().parent
R=D.parents[4]
def read(p):return json.loads(p.read_text())
def pin(p):
 b=p.read_bytes();return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
a=read(D/'R1_READER_ASSEMBLY_WITH_LOOK_BOOK.json')
prior=read(D/'READER_COPY_OVERRIDE.json')
book=read(D/'LOOK_BOOK_SETTLEMENT.json')
rows=a['selected_reader_sequence'];ids=[r['treatment_id'] for r in rows]
assert len(rows)==a['reader_count']==31 and len(set(ids))==31
assert a['source_30_treatment_copy_override']['sha']==pin(D/'READER_COPY_OVERRIDE.json')
assert rows[:-1]==[{'treatment_id':r['treatment_id'],'drawing_source':r['drawing_source'],'scoreproof_source':r['scoreproof_source']} for r in prior['treatments']]
assert ids[-1]=='P033-LOOK-BOOK' and not a['render_authorized'] and not a['release_eligible'] and not a['active_generation_queue']
r=rows[-1];p=R/r['drawing_source']['path'];assert pin(p)==r['drawing_source']['sha'];assert pin(R/r['fact_source']['path'])==r['fact_source']['sha']
svg=E.parse(p).getroot();assert (svg.get('width'),svg.get('height'),svg.get('viewBox'))==('1080','1920','0 0 1080 1920')
texts=[e.text for e in svg.iter() if e.tag.endswith('}text')];assert texts==r['allowed_ordered_visible_strings_static']
assert texts.count('ROUND 1 PLAYOFFS')==1
assert all(x not in '\n'.join(texts) for x in ['Byars','Pitts','Kaloper','15.1','15.2'])
assert {'−$76.00','$49.00','$125.00','3 WINNING TICKETS  ·  1 LOSING TICKET'}<=set(texts)
for t in book['tickets']:
 assert 'Bettor '+t['bettor_group'] in texts
 sign='+' if t['net_profit_cents']>=0 else '−'
 assert sign+'$'+f'{abs(t["net_profit_cents"])/100:.2f}' in texts
 assert '$'+f'{t["wager_cents"]/100:.2f}'+' stake  ·  '+f'{t["american_odds"]:+d}'+' odds' in texts
 for l in t['legs']:
  assert l['team_name']+(' +12' if l['selection']=='spread' else ' · Moneyline') in texts
assert sum(t['wager_cents'] for t in book['tickets'])==4900 and sum(t['gross_payout_cents'] for t in book['tickets'])==12500
assert book['net_house_cents']==-7600
print('PASS 30 original selections unchanged; one supplemental P033; 31 unique reader positions.')
print('PASS 1080×1920 SVG geometry and static reader copy, four ticket facts, public-anonymous labels, render/release held.')
