"""Compile and verify the current Week 12 PNG preparation packets.
This is a non-rendering source handoff; it never grants provider or release authority.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess

WEEK = Path("memo-os/week-12")
EVIDENCE = WEEK / "production-evidence/resume-2026-12-01"
CLOSURE = EVIDENCE / "editorial-closure"
PRIOR = "01f8b5567f2b8ece48bd418fd753d5cdb64416fa"
SECOND_PASS = "3f395b3e18b521fccfd9dd9d5f54e55bd626b50b"
IDS = [f"W12-P{i:02d}" for i in range(1, 35)]
CROP = Path("canon/characters/assets/lineups/2026-10-18-crops")
SPECIAL = {1: ["CHAR-AUSTIN-BYARS"], 32: ["CHAR-KEVIN-ZEEK", "CHAR-BRANDON-PRYOR"], 33: ["CHAR-PHILLIP-PITTS"]}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()

def read(root, path):
    return json.loads((root / path).read_bytes())

def require(value, reason):
    if not value:
        raise ValueError(reason)

def compile_packets(root):
    root = Path(root).resolve()
    copy_path = CLOSURE / "complete-reader-copy.json"
    current = read(root, copy_path)
    old_bytes = subprocess.check_output(["git", "show", f"{PRIOR}:{copy_path}"], cwd=root)
    prior = json.loads(old_bytes)
    copy_sha = sha((root / copy_path).read_bytes())
    old_sha = sha(old_bytes)
    for name in ("deterministic-audit.json", "shell-neutral-copyfit.json", "editorial-review-receipt.json"):
        require(read(root, CLOSURE / name)["source_sha256"] == old_sha, f"historical receipt unbound: {name}")
    pages = current["pages"]
    require([p["page_id"] for p in pages] == IDS, "exact folio count/order")
    require([p["page_id"] for p in prior["pages"]] == IDS, "historical folio identity")
    # Verify the historical P33 delta at its own exact checkpoint, not against
    # the newly revised manuscript. Then reconcile the separate prose-only pass.
    second_bytes = subprocess.check_output(["git", "show", f"{SECOND_PASS}:{copy_path}"], cwd=root)
    second = json.loads(second_bytes)
    require([p["page_id"] for p in second["pages"]] == IDS, "second-pass folio identity")
    changed = [p["page_id"] for p, q in zip(second["pages"], prior["pages"]) if canonical(p) != canonical(q)]
    require(changed == ["W12-P33"], "unreviewed historical page changes")
    for path, expected in current["source_files"].items():
        require(sha((root / WEEK / path).read_bytes()) == expected, f"source hash drift: {path}")
    revised = read(root, CLOSURE / "p33-back-to-the-futures-review.json")
    for path, expected in revised["source_hashes"].items():
        historic = subprocess.check_output(["git", "show", f"{SECOND_PASS}:{WEEK / path}"], cwd=root)
        require(sha(historic) == expected, f"historical P33 receipt drift: {path}")
    third = read(root, CLOSURE / "third-pass-verification.json")
    require(third["source_base_commit"] == SECOND_PASS and third["previous_copy_sha256"] == sha(second_bytes), "third-pass ancestor mismatch")
    require(third["source_sha256"] == copy_sha, "third-pass copy receipt stale")
    for file, key in [(WEEK / "W12_COMPLETE_REVISED_MANUSCRIPT_2026-12-01.md","manuscript_sha256"),
                      (CLOSURE / "twelve-perspectives.json","perspectives_sha256"),
                      (CLOSURE / "p33-compact-display-candidate.json","compact_sha256"),
                      (CLOSURE / "third-pass-geometry.json","geometry_sha256")]:
        require(sha((root/file).read_bytes()) == third[key], f"third-pass evidence drift: {file}")
    def without_prose(page):
        page = copy.deepcopy(page)
        page.pop("body", None)
        page.pop("word_count_body", None)
        if page["page_id"] == "W12-P32":
            page["teaser"].pop("display_copy", None)
            page["teaser"].pop("combined_word_count", None)
        return page
    require(third["changed_folios"] == IDS, "third-pass folio coverage")
    for p, q in zip(pages, second["pages"]):
        require(without_prose(p) == without_prose(q), f"non-prose drift: {p['page_id']}")
        require(p["body"] != q["body"], f"third-pass body not revised: {p['page_id']}")
        require(sha(canonical(p)) == third["page_source_sha256"][p["page_id"]], f"unreviewed copy: {p['page_id']}")
    geometry = read(root, CLOSURE / "third-pass-geometry.json")
    require(geometry["source_sha256"] == copy_sha and geometry["passed"] == 34 and not geometry["holds"], "third-pass geometry incomplete")
    require([x["page"] for x in geometry["results"]] == list(range(1,35)) and all(x["pass"] for x in geometry["results"]), "third-pass geometry folio mismatch")
    require(revised["passed"] == 14 and all(revised["checks"].values()), "P33 audit incomplete")
    compact = read(root, CLOSURE / "p33-compact-display-candidate.json")
    settled = read(root, EVIDENCE / "pittsys-settled-futures-standings.json")
    require(settled["settlement_status"] == "POSTED_IN_OWNER_LEDGER", "stale futures")
    require(compact["copyfit_receipt"]["fit"] and compact["copyfit_receipt"]["hero_art_reserve_px"] == 130, "P33 hero proof")
    require(compact["season_bettor_standings"] == settled["standings"] and compact["house_ledger"] == settled["house_ledger"], "P33 ledger mismatch")
    require(current["shell"] == "UNSELECTED", "unexpected shell selection; use approved handoff")
    result = read(root, EVIDENCE / "selected-manuscripts.json")["games"]
    packets = []
    for n, p in enumerate(pages, 1):
        contract = p["production_contract"]
        require(not p["native_render_authorized"] and not contract["render_authorized"], "candidate may not authorize render")
        require(contract["output_dimensions"] == [1080, 1920], "wrong native dimensions")
        require(p["body"] and p["headline"] and p["deck"], "missing reader copy")
        require(len(p["body"].split()) <= p["copy_budget_words"], "body budget")
        refs = []
        for a in contract.get("reference_assets", []):
            require(sha((root / a["path"]).read_bytes()) == a["sha256"], "reference bytes mismatch")
            refs.append(dict(a, authority="REGISTERED_PRESENTATION_CANDIDATE", provider_mount=False))
        if n in SPECIAL:
            require(contract["characters_present"] == SPECIAL[n], "special folio character IDs")
            for cid in SPECIAL[n]:
                asset = CROP / (cid + ".png")
                manifest = (root / "canon/characters" / cid / "REFERENCE_MANIFEST.yaml").read_text()
                digest = sha((root / asset).read_bytes())
                require(f'owner_crop_sha256: "{digest}"' in manifest, "special crop authority mismatch")
                refs.append({"id":cid,"path":str(asset),"sha256":digest,"authority":"COMMISSIONER_APPROVED_PRESENTATION_CANDIDATE_NOT_PRIMARY_SUPERSESSION","provider_mount":False})
        panels = []
        key = None
        if 9 <= n <= 26:
            game = result[(n-9)//3]
            require(p["selected_branch"] == game["branch"], "story outcome drift")
            key = "shared" if (n-9)%3 != 2 else game["branch"]
            if n == 14:
                key = "elimination"
            branches = contract["selected_panel_source"]["branches"]
            require(key in branches, "selected shot variant unavailable")
            panels = branches[key]["panels"]
            require(bool(panels), "missing selected shots")
        exact = {k:p[k] for k in ("headline","deck","body")}
        for k in ("score_panel","historical_score_panel"):
            if k in p:
                exact[k] = p[k]
        if n == 33:
            exact = compact["exact_display_copy"]
        elif n == 31:
            exact["conditional_display"] = p["conditional_display"]
            exact["two_win_obiwan_estimate"] = "8.95%"
        elif "rows" in p:
            exact["rows"] = p["rows"]
        if n == 8:
            exact["location_labels"] = ["Highland Stronghold", "Mud Dogs Swamp", "Red Leopards Ruins", "Slob Foothill Camp", "The LLC Boardroom", "Seven Deadly Chins Road Commons (proposed staging; Storm Bowl home anchor)"]
        if n == 16:
            exact["historical_score_panel"] = {"week":10,"His Majesty’s Blood":"208.76","Dr. Duckhook":"127.67"}
        q = {"page_id":p["page_id"],"stage":"PREPARED_NOT_AUTHORIZED","native_canvas":[1080,1920],"phone_canvas":[390,693],
             "copy_source_sha256":copy_sha,"page_source_sha256":sha(canonical(p)),"exact_reader_copy":exact,
             "character_reference_candidates":refs,"selected_visual_branch":key,"selected_shots":panels,
             "scene_context":contract.get("encounter"),"composition":contract["camera_and_composition"],
             "required_qa":contract["required_qa"],"remaining_gates":p["remaining_gates"],
             "shell":"UNSELECTED","provider_submission_allowed":False,"render_authorized":False}
        if n == 1:
            q["special_direction"] = read(root,CLOSURE/"cover-shell-audition-contract.json")
        if n == 32:
            q["special_direction"] = p["teaser"]
        if n == 33:
            q["special_direction"] = read(root,CLOSURE/"p33-back-to-the-futures-art-contract.json")
        packets.append(q)
    return {"status":"34_PREPARATION_PACKETS_VALIDATED__RENDER_HOLD","current_copy_sha256":copy_sha,"historical_copy_sha256":old_sha,
            "revision_reconciliation":{"unchanged_folios":33,"changed_folios":changed,"revised_p33_receipt":str(CLOSURE/"p33-back-to-the-futures-review.json"),
             "historical_receipts_are_not_current_whole_issue_approvals":True,"third_pass_changed_folios":third["changed_folios"],"third_pass_receipt":str(CLOSURE/"third-pass-verification.json"),"non_prose_contracts_unchanged":True},"packets":packets,"native_render_authorized":0,
            "release_note":"Actual approvals, shell selection, reference mounts, provider submission and native inspection are still required."}

if __name__ == "__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[2])
    ap.add_argument("--write",action="store_true")
    args=ap.parse_args()
    try:
        packet=compile_packets(args.root)
        target=args.root/CLOSURE/"png-preflight-packets.json"
        if args.write:
            target.write_text(json.dumps(packet,ensure_ascii=False,indent=2)+"\n")
        else:
            require(json.loads(target.read_text())==packet,"preflight packet stale; rebuild and review")
        print(json.dumps({"state":packet["status"],"packets":len(packet["packets"]),"revision":packet["revision_reconciliation"],"authorized":0},indent=2))
    except (ValueError,OSError,KeyError,TypeError,subprocess.CalledProcessError) as exc:
        ap.exit(2,f"HOLD: {exc}\n")
