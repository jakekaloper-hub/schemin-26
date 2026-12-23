#!/usr/bin/env python3
"""Verify candidate study lineage and guarded source content, not final art."""
import argparse, collections, hashlib, json, pathlib, re, sys
import xml.etree.ElementTree as ET
NS='{http://www.w3.org/2000/svg}'
BASE=pathlib.Path(__file__).resolve().parent
def sha(data): return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def norm(s): return ' '.join(s.split())
def texts(root): return [''.join(e.itertext()) for e in root.iter(NS+'text')]
def portrait(root):
    return next((e for e in list(root) if (e.tag==NS+'svg' and e.get('viewBox')=='0 0 1080 1920') or (e.tag==NS+'g' and e.get('transform','').startswith('translate('))),None)
def visual_signature(root,subject):
    ids={e.get('id'):e for e in root.iter() if e.get('id')}
    found=set(); out=[ET.tostring(subject)]
    def scan(el):
        for e in el.iter():
            for k,v in e.attrib.items():
                refs=re.findall(r'url\(#([^)]+)\)',v)
                if k.split('}')[-1]=='href' and v.startswith('#'): refs.append(v[1:])
                for ref in refs:
                    if ref in found or ref not in ids: continue
                    found.add(ref); out.append(ET.tostring(ids[ref])); scan(ids[ref])
    scan(subject); return b'\n'.join(out)
def geometry(root):
    return [root.get(k) for k in ('width','height','viewBox')]
def shapes(root):
    return sum(1 for e in root.iter() if e.tag.split('}')[-1] in ('path','ellipse','circle','rect','polygon','polyline','line','g','svg','use'))
def main():
    p=argparse.ArgumentParser(); p.add_argument('--predecessor',type=pathlib.Path,default=BASE.parent.parent/'W15_2_CORRECTIVE_CINEMATIC_DRAWING_LEDGER_2026-12-21.proposal.json'); p.add_argument('--original',type=pathlib.Path,default=BASE.parent/'2026-12-21-corrective'); p.add_argument('--revised',type=pathlib.Path,default=BASE); p.add_argument('--out',type=pathlib.Path,default=pathlib.Path('/tmp/w15_2_performance_validation.json')); args=p.parse_args()
    ledger=json.loads(args.predecessor.read_text()); results=[]
    for item in ledger['records']:
        id=item['treatment_id']; prev=args.original/(id+'.corrective-study.svg'); new=args.revised/(id+'.performance-study.svg'); result=dict(treatment_id=id,source_beat_ids=item['source_beat_ids'],source_exact_copy=item['source_exact_copy'],branch_guard=item['branch_guard'],prior_blob_sha=item['revised_blob_sha'],actual_result=None,render_authorized=False,release_eligible=False,problems=[])
        results.append(result)
        if not prev.exists(): prev=args.original/(id+'.svg')
        if not new.exists(): new=args.revised/(id+'.svg')
        if not new.exists(): result['problems'].append('missing new file'); continue
        try:
            old_data=prev.read_bytes(); new_data=new.read_bytes(); old=ET.fromstring(old_data); updated=ET.fromstring(new_data)
            result.update(prior_actual_sha=sha(old_data),revised_blob_sha=sha(new_data),old_bytes=len(old_data),new_bytes=len(new_data),old_shapes=shapes(old),new_shapes=shapes(updated))
            if result['prior_actual_sha']!=item['revised_blob_sha']: result['problems'].append('predecessor hash mismatch')
            if old_data==new_data: result['problems'].append('not changed')
            if geometry(old)!=geometry(updated): result['problems'].append('board geometry changed')
            po,pn=portrait(old),portrait(updated)
            if po is None or pn is None: result['problems'].append('missing 1080x1920 portrait geometry'); continue
            if geometry(po)!=geometry(pn) or po.get('transform')!=pn.get('transform'): result['problems'].append('portrait placement geometry changed')
            oldcopy=norm(' '.join(texts(po))); newcopy=norm(' '.join(texts(pn)))
            result['portrait_copy_equal']=oldcopy==newcopy
            if oldcopy!=newcopy: result['problems'].append('actual portrait text changed')
            if visual_signature(old,po)==visual_signature(updated,pn): result['problems'].append('portrait artwork unchanged')
            changed_geometry=any(ET.tostring(a)!=ET.tostring(b) for a,b in zip(po.iter(),pn.iter())) or len(list(po.iter()))!=len(list(pn.iter()))
            result['portrait_elements_changed']=changed_geometry or visual_signature(old,po)!=visual_signature(updated,pn)
            flat=' '.join(texts(updated))
            for beat in item['source_beat_ids']:
                if not re.search(r'(?<![\w-])'+re.escape(beat)+r'(?![\w-])',flat):
                    result['problems'].append('missing beat label '+beat)
            ext=[]; forbidden=[]
            for e in updated.iter():
                local=e.tag.split('}')[-1]
                if local in ('script','foreignObject','animate','set'): forbidden.append(local)
                for k,v in e.attrib.items():
                    if k.split('}')[-1]=='href' and not v.startswith('#'): ext.append(v[:120])
                    if k.split('}')[-1].lower().startswith('on'): forbidden.append(k)
            if ext or forbidden: result['problems'].append('new external references/active content')
            result['external_refs']=ext; result['active_content']=forbidden
        except Exception as exc: result['problems'].append(str(exc))
    good=sum(not x['problems'] for x in results)
    report={'status':'STRUCTURALLY_VALID_CANDIDATE_ONLY' if good==36 else 'INCOMPLETE_OR_REWORK','records_expected':36,'records_structural_pass':good,'source_beats':sum(len(x['source_beat_ids']) for x in results),'actual_result_selection':None,'render_authorized':False,'active_generation_queue':[],'release_eligible':False,'records':results}
    args.out.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='records'},indent=2))
    for r in results:
        if r['problems']: print(r['treatment_id'],r['problems'])
    return 0 if good==36 else 1
if __name__=='__main__':sys.exit(main())
