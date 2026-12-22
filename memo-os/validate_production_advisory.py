"""Validate an issue's advisory record; no mutation, renderer or authorization."""
import argparse, hashlib, json, sys
from pathlib import Path
LENSES = {'production design','environment','morphology/effects','costume/gear','character performance','action staging','pose/silhouette','camera','VFX/pipeline','color finishing','editorial rhythm','sound/motion'}
def blob(path):
    b=path.read_bytes()
    return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def validate(data, root):
    errors=[]
    def req(ok,msg):
        if not ok: errors.append(msg)
    def proof(p):
        if not isinstance(p,dict): return False
        try:
            f=(root/p['path']).resolve()
            return f.is_relative_to(root.resolve()) and f.is_file() and blob(f)==p['sha']
        except (KeyError,TypeError,OSError): return False
    ids=data.get('expected_treatment_ids',[])
    rows=data.get('treatments',[])
    req(bool(data.get('issue_id')),'issue identifier missing')
    req(bool(ids) and len(ids)==len(set(ids)),'expected IDs absent or repeated')
    req(len(rows)==len(ids) and set(r.get('id') for r in rows)==set(ids),'treatment coverage mismatch')
    for r in rows:
        req(proof(r.get('predecessor')) and proof(r.get('successor')) and r.get('predecessor')!=r.get('successor'),f'invalid lineage {r.get("id")}')
        req(r.get('copy_preserved') is True and bool(r.get('source_beat_ids')),f'copy/beat evidence missing {r.get("id")}')
    a=data.get('advisories',[])
    req(len(a)==12 and {v.get('lens') for v in a}==LENSES,'twelve distinct lenses required')
    for v in a:
        req(all(isinstance(v.get(k),str) and v[k].strip() for k in ('opportunity','change','acceptance_check','rationale','owner')),f'incomplete recommendation {v.get("lens")}')
        req(v.get('disposition') in {'APPLIED','PARTIAL','DEFERRED','REJECTED'},'invalid disposition')
        req(bool(v.get('targets')) and set(v['targets'])<=set(ids),'invalid target IDs')
        req(bool(v.get('evidence')) and all(proof(p) for p in v['evidence']),'invalid advisory evidence')
    covered=set()
    for rv in data.get('independent_reviews',[]):
        valid=bool(rv.get('reviewer')) and bool(rv.get('targets')) and set(rv['targets'])<=set(ids) and proof(rv.get('evidence'))
        req(valid,'invalid independent review receipt')
        if valid:
            for tid in rv['targets']:
                creator=next((r.get('creator') for r in rows if r.get('id')==tid),None)
                req(bool(creator) and creator!=rv['reviewer'],f'creator reviewed own work {tid}')
                if creator and creator!=rv['reviewer']: covered.add(tid)
    req(covered==set(ids),'independent coverage missing')
    findings=data.get('open_findings',[])
    for f in findings: req(all(f.get(k) for k in ('id','owner','next_action')),'incomplete open finding')
    if findings or any(v.get('disposition') in {'PARTIAL','DEFERRED'} for v in a):
        req(data.get('render_authorized') is False and data.get('release_eligible') is False,'open advisory work must hold release/render')
    # This contract cannot authorize a render even if it passes.
    req(data.get('render_authorized') is False and data.get('release_eligible') is False,'advisory-only ledger cannot authorize render or release')
    return errors
def main():
    p=argparse.ArgumentParser(); p.add_argument('ledger',type=Path);p.add_argument('--root',type=Path,default=Path('.'));a=p.parse_args()
    errors=validate(json.loads(a.ledger.read_text()),a.root)
    print(json.dumps({'advisory_ledger_valid':not errors,'render_authorized':False,'errors':errors},indent=2))
    return bool(errors)
if __name__=='__main__': sys.exit(main())
