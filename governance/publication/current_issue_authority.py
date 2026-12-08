"""Resolve W13+ authority only from the existing governed release evidence registry.

Never promotes a draft, issues an approval, trusts packet-supplied paths, or
falls back to historical issue registers. Positive path requires a separately
approved, exact-byte anchored issue register and its evidence artifacts.
"""
from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path

REQUIRED_CHECKS = {'fact_lock','editorial_acceptance','atlas_technology','character_authority','renderer_mount'}

def blob(data):
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()

def resolve_issue_authority(root: Path, packet: dict) -> dict:
    def hold(reason): return {'ready':False,'reason':reason}
    weeks=[]
    if type(packet.get('production_week')) is int: weeks.append(packet['production_week'])
    for key in ('candidate_id','page_id'):
        val=packet.get(key)
        if isinstance(val,str):
            m=re.match(r'^W(\d+)-',val)
            if m: weeks.append(int(m.group(1)))
    if not weeks or len(set(weeks))!=1 or not 13<=weeks[0]<=17: return hold('OWNING_ISSUE_ID_INVALID')
    week=weeks[0]; prefix=f'memo-os/week-{week}/publication-readiness/WEEK_{week:02d}'
    story_path=prefix+'_STORY_AUTHORITY_REGISTER.json'; char_path=prefix+'_12_CHARACTER_AUTHORITY_MATRIX.json'; fact_path=prefix+'_FACT_LOCK.md'
    issue_id=f'memo.2026.week-{week:02d}'; system_id=f'memo-week-{week:02d}-render-authority'
    def read(rel):
        p=(root/rel).resolve()
        if root.resolve() not in p.parents: raise ValueError('path outside root')
        return p.read_bytes()
    try:
        reg=json.loads(read('governance/release-evidence/registry.json'))
        systems=[x for x in reg['systems'] if x.get('system_id')==system_id]
        if len(systems)!=1 or systems[0].get('authority_state')!='ACTIVE': return hold('ISSUE_RELEASE_AUTHORITY_NOT_REGISTERED')
        sys=systems[0]; recs=[x for x in reg['receipts'] if x.get('receipt_id')==sys.get('current_receipt_id') and x.get('system_id')==system_id]
        if len(recs)!=1: return hold('ISSUE_RELEASE_RECEIPT_MISSING')
        rec=recs[0]; checks=rec.get('required_checks',[])
        if rec.get('result')!='PASS' or rec.get('unresolved_blockers')!=[] or not isinstance(checks,list) or any(x.get('conclusion')!='success' for x in checks) or not REQUIRED_CHECKS.issubset({x.get('name') for x in checks}): return hold('ISSUE_RELEASE_RECEIPT_NOT_ACCEPTED')
        if sys.get('anchor_path')!=story_path or rec.get('anchor_path')!=story_path: return hold('ISSUE_STORY_ANCHOR_WRONG')
        source=read(story_path)
        if rec.get('anchor_blob_sha')!=blob(source): return hold('ISSUE_STORY_ANCHOR_STALE')
        story=json.loads(source)
        if story.get('publication_id')!=issue_id or story.get('generation_state')!='PASS_TO_PRODUCTION': return hold('ISSUE_STORY_GENERATION_NOT_ACCEPTED')
        bindings=story.get('authority_artifacts',{})
        if set(bindings)!={char_path,fact_path}: return hold('ISSUE_REQUIRED_EVIDENCE_MISSING')
        char_bytes=read(char_path); fact=read(fact_path)
        if bindings[char_path]!=blob(char_bytes) or bindings[fact_path]!=blob(fact): return hold('ISSUE_REQUIRED_EVIDENCE_STALE')
        matrix=json.loads(char_bytes); rows=matrix['characters']; units=story['story_units']
        if matrix.get('publication_id')!=issue_id or len(rows)!=12 or len({x['character_id'] for x in rows})!=12 or any(not re.fullmatch(r'[0-9a-f]{64}',x.get('expected_sha256','')) for x in rows): return hold('ISSUE_CHARACTER_MATRIX_INVALID')
        if not units or len({x['story_unit_id'] for x in units})!=len(units) or any(x.get('status')!='CURRENT' or not re.fullmatch(r'[0-9a-f]{64}',x.get('story_authority_hash','')) or any(not isinstance(x.get(k),str) or not x[k].strip() for k in ('page_role','visual_job','prose_job','data_job','transition_job')) for x in units):return hold('ISSUE_STORY_UNITS_INVALID')
        return {'ready':True,'story_path':story_path,'story':story,'characters':{x['character_id']:x for x in rows}}
    except (OSError,ValueError,KeyError,TypeError,AttributeError): return hold('ISSUE_AUTHORITY_ARTIFACT_UNAVAILABLE_OR_INVALID')
