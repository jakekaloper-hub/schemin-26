"""Extend effective Week 12 packets into local, hash-checked execution handoffs.
This stages source bytes only, never renderer attachments or authorization.
"""
import argparse, hashlib, json, shutil
from pathlib import Path
from decimal import Decimal as D
from PIL import Image
from compile_visual_render_inputs import compile_visual, OUTPUT, refs_in, ROOT
W=Path("memo-os/week-12")
E=W/"production-evidence/resume-2026-12-01"
C=E/"editorial-closure"
H=W/"W12_TWELVE_OWNER_W1_W11_SPORTS_CHRONOLOGY_2026-11-25.json"
S=E/"sports.json"
F=E/"ffhub-chrome.json"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text())
def need(ok,msg):
    if not ok:raise ValueError(msg)
def ref(root,p):return {"path":str(p),"sha256":sha(root/p)}
def check(root,r):
    p=(root/r["path"]).resolve()
    need(p.is_relative_to(root.resolve()) and p.is_file() and sha(p)==r["sha256"],"invalid source: "+r["path"])
    if p.suffix.lower() in (".png",".jpg",".jpeg"):
        with Image.open(p) as im:im.verify()
    return p
def sports(root):
    h=load(root/H);s=load(root/S);f=load(root/F)
    owners={x["id"]:x for x in h["owners"]};stand={x["team_id"]:x for x in s["standings"]};odds=dict(f["baseline"]["rows"])
    result={}
    for i,g in enumerate(s["games"]):
        teams=[g["sides"][k] for k in ("away","home")];a,b=teams
        ids={t["team_id"] for t in teams};opening=[];slots=[];final=[]
        for t in teams:
            o=owners[t["team_id"]];rows=o["chronology"];need(len(rows)==11,"incomplete history")
            opening.append({"team":t["team"],"record":o["record"],"ppg":format(sum(D(str(x["points"])) for x in rows)/11,".2f"),"last_five":"".join(x["result"] for x in rows[-5:])})
            scores=[D(x["points"]) for x in t["direct_espn_slot_score_rows"] if x["started"]];need(sum(scores)==D(t["points"]),"starter total drift")
            slots.append({"team":t["team"],"top_two_starter_scores":[format(v,".2f") for v in sorted(scores,reverse=True)[:2]]})
            st=stand[t["team_id"]];final.append({"team":t["team"],"points":t["points"],"record":str(st["wins"])+"–"+str(st["losses"]),"seed":st["seed"],"sampled_playoff_pct":odds[t["team"]]})
        prior=[x for x in owners[a["team_id"]]["chronology"] if x["opponent"]==b["team_id"]];need(len(prior)==1,"prior meeting")
        p=prior[0];hi=s["player_highlights_flaim"]
        panels=[{"phase":"BEFORE_WEEK_12","teams":opening,"previous_meeting":{"week":p["week"],"teams":[a["team"],b["team"]],"points":[format(D(str(p["points"])),".2f"),format(D(str(p["against"])),".2f")]},"sources":[ref(root,H)]},{"phase":"WEEK_12_PLAYER_PERFORMANCE","selected_starters":[x for x in hi["starter_leaders"] if x["team_id"] in ids],"selected_bench":[x for x in hi["bench_highlights"] if x["team_id"] in ids],"slot_scores":slots,"note":"Selected highlights, not complete individual rankings; unnamed slots are not player identities.","sources":[ref(root,S)]},{"phase":"AFTER_WEEK_12","teams":final,"margin":g["margin"],"winner":g["winner"],"note":"December 1 FFHub sampled odds, not clinches.","sources":[ref(root,S),ref(root,F)]}]
        for j,panel in enumerate(panels):result[f"W12-P{9+3*i+j:02d}"]=panel
    return result
def build(root):
    root=root.resolve();effective=compile_visual(root);need(load(root/OUTPUT)==effective,"effective packet drift")
    custody=load(root/C/"current-reference-custody-and-audition-inputs.json")
    authority={}
    for r in custody["references"]:
        cid=r["character_id"];spec=Path("canon/characters")/cid/"T04_CHARACTER_SPEC.md"
        presentation={"path":r["presentation_crop"],"sha256":r["presentation_sha256"]};check(root,presentation)
        authority[cid]={"spec":ref(root,spec),"specification":(root/spec).read_text(),"presentation":presentation,"primary_conflict":r["primary_conflict"],"prior_primary_custody":r["primary_custody"],"provider_binding":False}
    need(len(authority)==12,"character coverage");panels=sports(root);pages=[]
    for p in effective["packets"]:
        pid=p["page_id"];subjects=[];refs={}
        for r in p["character_reference_candidates"]:
            k=r.get("id") or ("CHAR-AUSTIN-BYARS" if pid=="W12-P01" else None);need(k in authority,"subject unresolved")
            if k not in subjects:subjects.append(k)
        for r in p["character_reference_candidates"]+list(refs_in(p["scene_context"]))+p["visual_commission"].get("additional_character_evidence",[]):
            check(root,r);refs[r["path"]]=r
        for k in subjects:
            a=authority[k];refs[a["spec"]["path"]]=a["spec"]
        need(not p["provider_submission_allowed"] and not p["render_authorized"],"false authorization")
        pages.append({"page_id":pid,"source_page_sha256":p["page_source_sha256"],"subjects":subjects,"references":list(refs.values()),"sports_panel":panels.get(pid),"native_canvas":p["native_canvas"],"phone_canvas":p["phone_canvas"],"provider_attachment_verified":False,"provider_submission_allowed":False,"render_authorized":False})
    need([p["page_id"] for p in pages]==[f"W12-P{i:02d}" for i in range(1,35)],"folio sequence")
    return effective,authority,pages
def stage(root,out):
    root=root.resolve();out=out.resolve();need(not out.exists() and not out.is_relative_to(root),"new private external staging required")
    effective,authority,pages=build(root);out.mkdir(mode=0o700,parents=True)
    for p,row in zip(effective["packets"],pages):
        d=out/p["page_id"];d.mkdir(mode=0o700)
        for r in row["references"]:
            src=check(root,r);dst=d/"sources"/r["path"];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);need(sha(dst)==r["sha256"],"copy drift")
        payload={"packet":p,"character_locks":{k:authority[k] for k in row["subjects"]},"handoff":row}
        (d/"REQUEST.json").write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n")
        row["request_sha256"]=sha(d/"REQUEST.json")
    receipt={"status":"LOCAL_BYTES_STAGED__PROVIDER_HOLD","source_effective_sha256":sha(root/OUTPUT),"characters":{k:{a:b for a,b in v.items() if a!="specification"} for k,v in authority.items()},"folios":pages,"provider_attachment_count":0,"native_render_authorized":0}
    (out/"RECEIPT.json").write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n");return receipt
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--out",type=Path,required=True);ap.add_argument("--receipt",type=Path);a=ap.parse_args();r=stage(ROOT,a.out)
    if a.receipt:a.receipt.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n")
    print("Staged",len(r["folios"]),"folios; zero provider attachments")
