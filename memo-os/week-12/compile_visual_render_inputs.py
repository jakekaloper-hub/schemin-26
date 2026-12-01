"""Bind the current Week 12 visual commissions to existing exact-copy packets.
Preparation only: no provider invocation, authority promotion, or artwork.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
CLOSURE=Path("memo-os/week-12/production-evidence/resume-2026-12-01/editorial-closure")
BASE=CLOSURE/"png-preflight-packets.json"
VIS=CLOSURE/"visual-commissions.json"
OUTPUT=CLOSURE/"effective-visual-render-inputs.json"
IDS=[f"W12-P{i:02d}" for i in range(1,35)]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def need(c,m):
    if not c:raise ValueError(m)

def verify_ref(root,ref):
    p=(root/ref["path"]).resolve()
    need(p.is_relative_to(root.resolve()),"reference outside repository")
    need(p.is_file() and sha(p)==ref["sha256"],f"source drift: {ref['path']}")

def refs_in(obj):
    if isinstance(obj,dict):
        if "path" in obj and "sha256" in obj:
            yield obj
        for value in obj.values():yield from refs_in(value)
    elif isinstance(obj,list):
        for value in obj:yield from refs_in(value)

def compile_visual(root):
    root=Path(root).resolve()
    b=read(root/BASE);v=read(root/VIS)
    need(v["source_preflight"]["path"]==str(BASE) and v["source_preflight"]["sha256"]==sha(root/BASE),"stale visual commissions")
    for a in refs_in(v):verify_ref(root,a)
    need([x["page_id"] for x in v["pages"]]==[x["page_id"] for x in b["packets"]]==IDS,"folio mismatch")
    need(v["global_shell"]=="UNSELECTED" and not v["publication_authorized"],"invalid visual authority")
    need(v["pages"][0]["location"]==v["pages"][22]["public_scene"],"P01/P23 geography drift")
    need(v["pages"][0]["location"]["location_parent"]=="LOC-LEAGUE-CHAMBER" and
         v["pages"][0]["location"]["landmarks"]==["records desk","map wall"],"public scene source anchors missing")
    need(len({x["visual_direction"] for x in v["pages"]})==34,"generic duplicate visual commissions")
    rankrefs=[a["id"] for n in (4,5) for a in v["pages"][n]["character_references"]]
    need(len(rankrefs)==len(set(rankrefs))==12,"rank portrait coverage")
    sports=read(root/v["sports_source"]["path"])
    names={x["team_id"]:x["team"] for x in sports["standings"]}
    packets=[]
    for n,(p,q) in enumerate(zip(b["packets"],v["pages"]),1):
        need(p["page_source_sha256"]==q["page_source_sha256"],"stale folio")
        need(q["visual_direction"] and q["lettering_direction"] and q["continuity_rule"],"incomplete visual commission")
        need(not any(q[k] for k in ("render_authorized","provider_submission_allowed")),"false authority")
        if 9<=n<=26:
            need(q["source_selected_shots"]==p["selected_shots"] and q["selected_visual_branch"]==p["selected_visual_branch"],"conditional scene drift")
            need(q["location"]["parent"] and q["location"]["packet"] and not q["location"]["provider_environment_mount"],"unresolved scene source")
        out=copy.deepcopy(p)
        out["composition"]=q["visual_direction"]
        if 9<=n<=26:
            g=sports["games"][(n-9)//3]
            out["exact_reader_copy"]["matchup_masthead"]=g["sides"]["away"]["team"]+" at "+g["sides"]["home"]["team"]
        if n==22:
            out["exact_reader_copy"]["historical_score_panel"]=b["packets"][22]["exact_reader_copy"]["historical_score_panel"]
            out["exact_reader_copy"]["private_ticket_label"]="Week 11 — Austin Byars — The LLC — $14.00 stake (lost)"
        if n==27:
            for key in ("starter_leaders","bench_highlights"):
                for row in out["exact_reader_copy"]["rows"][key]:
                    row["team"]=names[row["team_id"]]
        if n==28:
            t=read(root/v["transaction_category_source"]["path"])["confirmed_completed"]
            out["exact_reader_copy"]["rows"]["category_counts"]=t["by_type"]
            out["exact_reader_copy"]["rows"]["completed_trade_count_at_source_cutoff"]=t["trade_events_in_matched_completed_subset"]
        out["character_reference_candidates"]=q["character_references"]
        out["scene_context"]=q["location"] if n!=23 else {"private_scene":q["location"],"later_public_scene":q["public_scene"],"temporal_cut_required":True}
        out["selected_shots"]= [{"id":"effective-commission","shot":q["visual_family"],"direction":q["visual_direction"]}] if 9<=n<=26 else []
        out["source_selected_shots"]=p["selected_shots"]
        out["visual_commission"]=q
        out["stage"]="VISUAL_COMMISSION_BOUND__NOT_AUTHORIZED"
        out["provider_submission_allowed"]=False
        out["render_authorized"]=False
        packets.append(out)
    return {"schema":"schemin.week12.effective.visual.render.inputs.v1",
            "status":"VISUAL_COMMISSION_BOUND__GENERATION_HOLD",
            "preflight_sha256":sha(root/BASE),"visual_commission_sha256":sha(root/VIS),
            "packets":packets,"native_render_authorized":0,
            "release_note":"Source-linked visual preparation only. Exact environment and provider bindings, approvals, selected shell and actual pixel QA remain open."}

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root",type=Path,default=ROOT)
    ap.add_argument("--write",action="store_true")
    a=ap.parse_args()
    try:
        result=compile_visual(a.root)
        p=a.root/OUTPUT
        if a.write:p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
        else:need(read(p)==result,"effective render inputs stale")
        print("34/34 source-linked visual render inputs validated; authorized 0/34")
    except (KeyError,ValueError,OSError) as exc:
        ap.exit(2,f"HOLD: {exc}\n")
