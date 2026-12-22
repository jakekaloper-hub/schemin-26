#!/usr/bin/env python3
"""Issue-specific successor preflight overlay. No renderer calls or job submission."""
import argparse
import copy
import hashlib
import io
import json
from pathlib import Path
import re
import struct
import zlib
from PIL import Image

SHA1 = re.compile(r"^[0-9a-f]{40}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")
HERE = Path(__file__).resolve().parent
BLOCKED = "PROVIDER_CAPABILITY_BLOCKED"
P033 = "P033-LOOK-BOOK"
HARD_FAILURES = ("geometry", "provenance", "identity", "typography", "canon", "mount", "source", "score", "authorization")


def require(test, detail):
    if not test:
        raise ValueError(detail)


def blob_hash(raw):
    return hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()


def check_manifest(m, root=None, tree_proof=None):
    records = m["records"]
    ids = [x["treatment_id"] for x in records]
    require(m["authority"] == "PREPRODUCTION_ONLY_NO_RENDER", "authority")
    require(m["edition"] == "ROUND 1 PLAYOFFS", "edition")
    require(m["reader_count"] == 31 and m["held_count"] == 30 and len(ids) == len(set(ids)) == 30, "selection")
    require([x["reader_position"] for x in records] == list(range(1, 31)), "order")
    require(P033 not in ids and len(m["archived_unselected"]) == 6 and not set(ids).intersection(m["archived_unselected"]), "protected/archived")
    require(m["protected_p033"]["status"] == "COMMISSIONER_ACCEPTED_EXACT_SIZE_DELIVERY_EXPORT_NOT_NATIVE_MASTER", "P033 disposition")
    require(m["protected_p033"]["native_master_accepted"] is False and m["protected_p033"]["render_authorized"] is False and m["protected_p033"]["release_eligible"] is False, "P033 native/release control")
    require(m["protected_p033"]["delivery_dimensions"] == [1080,1920] and m["protected_p033"]["raw_dimensions"] != [1080,1920], "P033 provenance")
    require(m["route_status"] == BLOCKED and m["authorized_generation_queue"] == [] and m["actual_mount_receipt_count"] == 0, "queue integrity")
    pins = m["source_pins"] + [m["protected_p033"]["drawing_source"]] + [x["drawing_source"] for x in records] + [x["scoreproof"]["source"] for x in records if x["scoreproof"]]
    require(len(pins) == len(set(x["path"] for x in pins)), "unique source pins")
    for q in pins:
        require(bool(SHA1.fullmatch(q["sha"])), "invalid Git hash")
        if root:
            require(blob_hash((root/q["path"]).read_bytes()) == q["sha"], "source byte drift: "+q["path"])
        if tree_proof:
            require(tree_proof["checkpoint"] == m["checkpoint"], "tree commit drift")
            require(tree_proof["blobs"].get(q["path"]) == q["sha"], "tree pin drift: "+q["path"])
    for x in records:
        require(x["authorization"] == "HELD" and x["actual_mount_receipts"] == [] and x["actual_artifact"] is None and x["release_eligible"] is False, "scope leak: "+x["treatment_id"])
        require(x["source_preview_status"] == "SUPERSEDED_NOT_EXECUTABLE", "stale preview")
        static=x["exact_static_copy"]
        require(isinstance(static,list) and all(isinstance(s,str) for s in static), "copy shape")
        require(not any(re.search(r"\b(?:W(?:eek\s*)?)?15\s*\.\s*[12]\b|\bP0\d\d(?:-W\d+)?\b|\b(?:Page|Folio)\s+\d+\b",s,re.I) for s in static),"internal reader identifier")
        refs=all_refs(x)
        require(len(refs) == len({r["reference_id"] for r in refs}), "duplicate ref")
        require(all(SHA256.fullmatch(r["sha256"]) for r in refs), "invalid reference byte hash")
    scored={x["treatment_id"]:x["scoreproof"]["visible_strings"] for x in records if x["scoreproof"]}
    require(scored == {"P030-W3":["Slob on my Dobb","188.04","Red Leopards","148.40"],"P021-W6":["Three Dreaded Snake","139.34","D0nkey K0ng","104.54"],"P012-W12":["Dr. Duckhook","179.70","Seven Deadly Chins","128.76"]}, "score truth")
    require("ROUND 1 PLAYOFFS" in records[0]["exact_static_copy"], "cover title")
    require(len(m["approved_result_winner_team_ids"]) == 3 and set(m["approved_result_winner_team_ids"]) == {3,6,12}, "winner truth")
    require(sum(len(all_refs(x)) for x in records)==m["required_reference_inventory_instances_including_optional"], "reference census")
    return {"held":len(ids),"archived":len(m["archived_unselected"]),"source_pins":len(pins),"score_proofs":len(scored),"all_mounts_actual":0,"source_bytes_verified":bool(root),"remote_tree_pins_compared":bool(tree_proof)}



def check_exact_selection(m, root):
    """Verify 7 actual source byte readbacks and authoritative ordering / score bindings."""
    records=m["records"]
    byname={Path(p["path"]).name:p for p in m["source_pins"]}
    def get(name):
        pin=byname[name]
        raw=(root/pin["path"]).read_bytes()
        require(blob_hash(raw)==pin["sha"],"source bytes drift "+name)
        return json.loads(raw)
    assembly=get("R1_READER_ASSEMBLY_WITH_LOOK_BOOK.json")
    selection=get("READER_SELECTION.json")
    copy_override=get("READER_COPY_OVERRIDE.json")
    result=get("RESULT_SOURCE.json")
    chosen=assembly["selected_reader_sequence"]
    chosen_ids=[x["treatment_id"] for x in chosen]
    actual_ids=[x["treatment_id"] for x in records]
    require(chosen_ids==actual_ids+[P033] and selection["reader_selected_ids"]==actual_ids,"authoritative selection order / P033 placement")
    require(chosen[-1]["drawing_source"]==m["protected_p033"]["drawing_source"],"P033 source drift")
    require(selection["archived_unselected_ids"]==m["archived_unselected"],"authoritative archive drift")
    require(selection["winner_team_ids"]==m["approved_result_winner_team_ids"],"authoritative winner drift")
    require(copy_override["source_selection"]==byname["READER_SELECTION.json"],"copy override selection pin drift")
    require(assembly["source_30_treatment_copy_override"]==byname["READER_COPY_OVERRIDE.json"],"assembly copy pin drift")
    require(selection["result_source"]==byname["RESULT_SOURCE.json"],"result pin drift")
    override_byid={r["treatment_id"]:r for r in copy_override["treatments"]}
    for x,y in zip(records,chosen):
        require(x["drawing_source"]==y["drawing_source"] and x["exact_static_copy"]==override_byid[x["treatment_id"]]["allowed_ordered_visible_strings_static"],"drawing / static copy drift "+x["treatment_id"])
        if x["scoreproof"]:
            v=x["scoreproof"]
            require(v["source"]==y["scoreproof_source"]==selection["scoreproofs"][x["treatment_id"]],"scoreproof binding drift")
            raw=(root/v["source"]["path"]).read_bytes()
            require(blob_hash(raw)==v["source"]["sha"],"scoreproof bytes drift")
            require(all((">"+t+"<").encode() in raw for t in v["visible_strings"]),"scoreproof visible copy drift")
            found=False
            for match in result["week15"]["data"]["matchups"]:
                if not match.get("away") or match["winner"] not in {"HOME","AWAY"}: continue
                winner=match["home"] if match["winner"]=="HOME" else match["away"]
                loser=match["away"] if match["winner"]=="HOME" else match["home"]
                if winner["teamId"]==v["winner_id"] and loser["teamId"]==v["loser_id"]:
                    found=([winner["teamName"],f'{winner["totalPoints"]:.2f}',loser["teamName"],f'{loser["totalPoints"]:.2f}']==v["visible_strings"])
            require(found,"score facts drift")
    return {"fresh_blob_hash_matches":7,"ordered_selected":31,"provider_score_pairs":3,"archived_treatments":6}

def all_refs(record):
    return record["base_reference_requirements"]+record["conditional_equipment_reference_requirements"]+record["conditional_detached_cutaway_reference_requirements"]


def required_refs(record, gear=False, cutaway=False):
    return (record["base_reference_requirements"] + (record["conditional_equipment_reference_requirements"] if gear else []) + (record["conditional_detached_cutaway_reference_requirements"] if cutaway else []))


def hypothetical_gate(record, evidence):
    """Synthetic acceptance-policy stress model only: never produces a render job or call."""
    failures=[]
    if evidence.get("treatment_id") != record["treatment_id"] or evidence.get("treatment_id")==P033: failures.append("authorization")
    if evidence.get("explicit_render_authorization") is not True or evidence.get("prior_authorization_consumed") is not False: failures.append("authorization")
    if evidence.get("source_sha") != record["drawing_source"]["sha"] or evidence.get("source_recompiled") is not True: failures.append("source")
    if evidence.get("capability_verified") is not True or evidence.get("raw_dimensions") != [1080,1920] or evidence.get("decode_ok") is not True: failures.append("geometry")
    if evidence.get("raw_unmodified") is not True or not SHA256.fullmatch(str(evidence.get("raw_sha256",""))) or evidence.get("raw_sha256")!=evidence.get("reviewed_sha256"): failures.append("provenance")
    if evidence.get("role_and_scope_approved") is not True or evidence.get("atlas_world_tech_gate") is not True or evidence.get("canon_verified") is not True: failures.append("canon")
    if evidence.get("identity_verified") is not True or evidence.get("morphology_verified") is not True or evidence.get("c1_verified") is not True: failures.append("identity")
    expected=sorted((r["reference_id"], r["character_id"],r["sha256"]) for r in required_refs(record,evidence.get("gear_selected") is True,evidence.get("cutaway_selected") is True))
    observed=sorted((r.get("reference_id"),r.get("character_id"),r.get("mounted_byte_sha256")) for r in evidence.get("mount_receipts",[]) if r.get("deterministic_subject_binding_receipt") is True)
    if expected != observed: failures.append("mount")
    if evidence.get("copy_matches_order") is not True or evidence.get("text_margin_min_px",0)<108 or evidence.get("phone_readable") is not True: failures.append("typography")
    if record["scoreproof"] and evidence.get("score_strings")!=record["scoreproof"]["visible_strings"]: failures.append("score")
    if evidence.get("independent_visual_qa") is not True or evidence.get("fact_lock") is not True: failures.append("canon")
    return (not failures, sorted(set(failures)))


def nominal_evidence(record):
    # Invented values ONLY for fault-injection harness. No actual authority or mount receipt.
    return {"treatment_id":record["treatment_id"],"explicit_render_authorization":True,"prior_authorization_consumed":False,
            "source_sha":record["drawing_source"]["sha"],"source_recompiled":True,"capability_verified":True,
            "raw_dimensions":[1080,1920],"decode_ok":True,"raw_unmodified":True,"raw_sha256":"a"*64,"reviewed_sha256":"a"*64,
            "role_and_scope_approved":True,"atlas_world_tech_gate":True,"canon_verified":True,"identity_verified":True,"morphology_verified":True,"c1_verified":True,
            "gear_selected":True,"cutaway_selected":True,"mount_receipts":[{"reference_id":r["reference_id"],"character_id":r["character_id"],"mounted_byte_sha256":r["sha256"],"deterministic_subject_binding_receipt":True} for r in all_refs(record)],
            "copy_matches_order":True,"text_margin_min_px":108,"phone_readable":True,"score_strings":record["scoreproof"]["visible_strings"] if record["scoreproof"] else None,
            "independent_visual_qa":True,"fact_lock":True}


def stress(m):
    records=m["records"]
    scenarios=[("nominal",None,True),("wrong_size",("raw_dimensions",[916,1717]),False),("delivery_not_native",("raw_unmodified",False),False),
               ("stale_source",("source_sha","0"*40),False),("identity_fail",("identity_verified",False),False),("typography_fail",("copy_matches_order",False),False),
               ("phone_margin_fail",("text_margin_min_px",107),False),("no_authorization",("explicit_render_authorization",False),False),
               ("duplicate_submission",("prior_authorization_consumed",True),False),("route_unproven",("capability_verified",False),False),
               ("mount_absent",("mount_receipts",[]),False),("subject_binding",("subject_binding_mismatch",True),False),("fabricated_score",("score_strings",["0"]),False),
               ("protected_P033",("treatment_id",P033),False),("raw_hash_mismatch",("reviewed_sha256","b"*64),False),("fact_unlocked",("fact_lock",False),False),
               ("role_unapproved",("role_and_scope_approved",False),False),("phone_unreadable",("phone_readable",False),False),("decoder_failed",("decode_ok",False),False),
               ("technical_world_gate",("atlas_world_tech_gate",False),False)]
    scored=[r for r in records if r["scoreproof"]]
    refed=[r for r in records if all_refs(r)]
    counts={"synthetic_accept":0,"synthetic_deny":0,"expected_decisions_matched":0,"total":0}
    for i in range(100):
        name,mutation,expected=scenarios[i%len(scenarios)]
        r=(scored[i%len(scored)] if name=="fabricated_score" else refed[i%len(refed)] if name in {"mount_absent","subject_binding"} else records[i%len(records)])
        e=nominal_evidence(r)
        if mutation:
            k,v=mutation
            if k=="subject_binding_mismatch":
                e["mount_receipts"][0]["deterministic_subject_binding_receipt"]=False
            else:
                e[k]=v
        accepted, reasons=hypothetical_gate(r,e)
        require(accepted==expected, f"stress mismatch {i} {name} {reasons}")
        counts["synthetic_accept" if accepted else "synthetic_deny"]+=1
        counts["total"]+=1
        counts["expected_decisions_matched"]+=1
    # Negative-control checks of manifest itself: prevent protected item, archive leak, authorization leak, score drift.
    for edit in ("queue","archive","protection","score","identity"):
        a=copy.deepcopy(m)
        if edit=="queue": a["authorized_generation_queue"]=["P001"]
        elif edit=="archive": a["archived_unselected"][0]=a["records"][0]["treatment_id"]
        elif edit=="protection": a["protected_p033"]["native_master_accepted"]=True
        elif edit=="score": next(x for x in a["records"] if x["scoreproof"])["scoreproof"]["visible_strings"][1]="188.05"
        elif edit=="identity": next(x for x in a["records"] if x["base_reference_requirements"])["base_reference_requirements"][0]["sha256"]="unknown"
        try: check_manifest(a)
        except ValueError: continue
        raise ValueError("negative control escaped: "+edit)
    for i in range(100):
        r=records[i%len(records)]
        require(hypothetical_gate(r,nominal_evidence(r))[0],"nominal transaction failed")
    counts["independent_nominal_simulations_passed"]=100
    counts["manifest_negative_controls"]=5
    counts["actual_image_attempts"]=0
    return counts


def actual_png_report(path, expected_sha):
    raw=Path(path).read_bytes()
    require(raw[:8]==b"\x89PNG\r\n\x1a\n","invalid signature")
    require(struct.unpack(">I",raw[8:12])[0]==13 and raw[12:16]==b"IHDR","invalid IHDR")
    require(zlib.crc32(raw[12:29])&0xffffffff==struct.unpack(">I",raw[29:33])[0],"IHDR CRC")
    dims=list(struct.unpack(">II",raw[16:24]))
    with Image.open(io.BytesIO(raw)) as im:
        require(im.format=="PNG" and list(im.size)==dims and im.n_frames==1,"decode geometry")
        im.verify()
    with Image.open(io.BytesIO(raw)) as im: im.load()
    sha=hashlib.sha256(raw).hexdigest()
    require(sha==expected_sha,"asset bytes drift")
    return {"dimensions":dims,"sha256":sha,"bytes":len(raw),"exact_geometry":dims==[1080,1920],"native_provenance_claim":False}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--manifest",type=Path,default=HERE/"R1_RENDER_READINESS_MANIFEST.json")
    ap.add_argument("--root",type=Path,help="optional complete checked out source tree for fresh Git blob hashes")
    ap.add_argument("--selection-proof-root",type=Path,help="partial repository-root with assembly, selection, result, copy, scoreproof byte files")
    ap.add_argument("--tree-proof",type=Path,help="optional pinned remote tree proof for source comparison")
    ap.add_argument("--p033-raw",type=Path)
    ap.add_argument("--p033-delivery",type=Path)
    a=ap.parse_args()
    m=json.loads(a.manifest.read_text())
    out={"scope":"issue-specific preflight; no job, receipt authority, release or native proof", "integrity":check_manifest(m,a.root,json.loads(a.tree_proof.read_text()) if a.tree_proof else None),"simulation":stress(m)}
    if a.selection_proof_root or a.root:
        out["exact_selection"]=check_exact_selection(m,a.selection_proof_root or a.root)
    if a.p033_raw:
        out["P033_raw"]=actual_png_report(a.p033_raw,m["protected_p033"]["raw_sha256"])
        require(out["P033_raw"]["dimensions"]==m["protected_p033"]["raw_dimensions"],"raw geometry drift")
    if a.p033_delivery:
        out["P033_delivery"]=actual_png_report(a.p033_delivery,m["protected_p033"]["delivery_sha256"])
        require(out["P033_delivery"]["dimensions"]==[1080,1920],"delivery geometry drift")
    print(json.dumps(out,indent=2))

if __name__=="__main__":
    main()
