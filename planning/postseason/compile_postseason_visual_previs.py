"""Read-only Memo V5.5 postseason previsualization hydration.

Candidate design packets are not reference bytes, renderer authority or a live issue.
"""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
POST = ROOT / "planning" / "postseason"
ADAPTERS = ROOT / "world" / "location-control-plane" / "adapters"
if str(ADAPTERS) not in sys.path:
    sys.path.insert(0, str(ADAPTERS))
from postseason_candidate_adapter import compile_postseason_candidate_packet

def _read(name):
    return json.loads((POST / "visual" / name).read_text(encoding="utf-8"))

def require(condition, message):
    if not condition:
        raise ValueError(message)

def verify_source_pins(manifest):
    require(len(manifest["source_pins"]) == len({p["path"] for p in manifest["source_pins"]}), "Duplicate source pin")
    for pin in manifest["source_pins"]:
        path = ROOT / pin["path"]
        data = path.read_bytes()
        blob = hashlib.sha1(b"blob " + str(len(data)).encode() + bytes([0]) + data).hexdigest()
        require(blob == pin["git_blob_sha"], "Source drift: " + pin["path"])

def load_previs(verify=True):
    manifest = _read("POSTSEASON_2026_MEMO_PREVIS.proposal.json")
    references = _read("POSTSEASON_ENVIRONMENT_PREVIS.proposal.json")
    require(manifest["status"] == "MATCHUP_NEUTRAL_PREPRODUCTION_ONLY", "Invalid template authority")
    require(references["status"] == "INTERNAL_SOURCE_BOUND_DESIGN_ONLY", "Invalid reference authority")
    require(not manifest["global_gates"]["publication"] and not manifest["global_gates"]["world_writeback"], "Unexpected release")
    if verify:
        verify_source_pins(manifest)
    return manifest, references

def compile_folio(folio_id, *, manifest=None, references=None):
    if manifest is None or references is None:
        manifest, references = load_previs()
    require(manifest["status"] == "MATCHUP_NEUTRAL_PREPRODUCTION_ONLY", "Template authority invalid")
    require(not manifest["global_gates"]["qualification_locked"] and not manifest["global_gates"]["publication"],
            "Pre-lock template cannot claim event lock or publication")
    matches = [(i, p) for i in manifest["issues"] for p in i["pages"] if p["folio_id"] == folio_id]
    require(len(matches) == 1, "Unknown or duplicate postseason folio")
    issue, page = matches[0]
    require(all(page[k] is None for k in ("participants", "fixture_id", "draw_id", "official_result", "temporal_canon_receipt")), "Pre-lock template contains live participants or result")
    require(not page["character_reference_ids"], "Pre-lock template cannot bind characters")
    require(page["deterministic_data_layer"]["value"] is None and not page["deterministic_data_layer"]["generated_text_allowed"],
            "Uncertified or model-generated data")
    require(not page["render_eligible"] and not page["publication_eligible"], "Template cannot release")
    require(issue["official_entrants"] is None and issue["official_results"] is None and issue["cover_lock"] is None,
            "Issue has premature source or cover lock")
    boards = [b for k in ("arena_boards", "support_boards", "subordinate_boards", "heritage_boards")
              for b in references[k] if b["reference_id"] == page["environment_reference_id"]]
    require(len(boards) == 1, "Missing or duplicate reference board")
    board = boards[0]
    loc = compile_postseason_candidate_packet(page["location_handle"], 2026, consumer="MEMO")
    require(loc["status"] == "DRAFT_CONTEXT_ONLY" and not loc["render_eligible"], "Location authority changed")
    require(not board["render_eligible"] and not board["publication_eligible"], "Reference not candidate-only")
    node = loc["location"].get("node_id")
    handle = page["location_handle"]
    if "venue_id" in board:
        require(loc["location"].get("venue_candidate_id") == board["venue_id"], "Arena board/location mismatch")
        require(all(s["reference_bytes"] is None and not s["render_eligible"] for s in board["camera_boards"]),
                "Unapproved camera reference bytes")
    elif "node_id" in board:
        require(board["node_id"] == node, "Support board/location mismatch")
        require(board["reference_bytes"] is None, "Unapproved support reference bytes")
    else:
        require(handle.split("::")[0] == board["location_handle"].split("::")[0], "Subordinate/heritage board mismatch")
        require(board["reference_bytes"] is None, "Unapproved subordinate reference bytes")
    if page.get("arena_node"):
        require(node == page["arena_node"], "Venue binding mismatch")
        require(page["round"] == issue["round"] and board["week"] == issue["week"], "Wrong permanent round")
        require(any(s["shot_id"] == page["camera_id"] and s["fixed_handles"] == page["fixed_feature_handles"] for s in board["camera_boards"]), "Shot mismatch")
        require(page["stage_position_template"] in board["stage_positions"], "Stage geometry mismatch")
        require(page["stage_position_template"]["name"] == page["phase"], "Stage phase mismatch")
        require(len(page["principal_action_slots"]) == 2 and [a["role"] for a in page["principal_action_slots"]] == ["A", "B"]
                and all(a["character_id"] is None and a["action"] is None and a["personally_performs_required"]
                        for a in page["principal_action_slots"]), "Surrogate or premature principal assignment")
    require(issue["week"] == 17 or loc["location"].get("access_status") != "HOLD_CHAMPIONSHIP_REVEAL_AND_ATLAS",
            "Championship reveal leaked into earlier issue")
    return {"schema": "schemin.postseason.memo_folio_hydration.v1", "status": "DRAFT_CONTEXT_ONLY",
            "week": issue["week"], "page_packet": page, "candidate_location_context": loc,
            "environment_board": board, "character_reference_authority": "UNBOUND_PENDING_OFFICIAL_PAIRING_AND_APPROVED_SOURCE_BYTES",
            "render_eligible": False, "publication_eligible": False, "world_writeback": False}


def compile_empty_environment_candidate(reference_id, *, shot_id=None):
    """F10 reversible, character-free concept generation. NOT a page render permit."""
    manifest, refs = load_previs()
    boards = [b for group in ("arena_boards", "support_boards", "subordinate_boards", "heritage_boards")
              for b in refs[group] if b["reference_id"] == reference_id]
    require(len(boards) == 1, "Unknown or duplicate environment candidate")
    b = boards[0]
    require(not b["render_eligible"] and not b["publication_eligible"], "Unexpected production authority")
    if "camera_boards" in b:
        shots = [s for s in b["camera_boards"] if s["shot_id"] == shot_id] if shot_id else b["camera_boards"][:1]
        require(len(shots) == 1, "Unknown or ambiguous shot")
        s = shots[0]
        require(s["reference_bytes"] is None and not s["render_eligible"], "Unexpected reference approval")
        prompt = s["empty_reference_prompt"]
        handle = b["venue_id"]
        fixed = s["fixed_handles"]
        shot_id = s["shot_id"]
    else:
        require(shot_id is None, "Support board has no camera-shot selector")
        require(b["reference_bytes"] is None, "Unexpected reference approval")
        prompt = b["reference_prompt"]
        handle = b.get("feature_handle") or b.get("location_handle")
        fixed = [handle]
    loc = compile_postseason_candidate_packet(handle, 2026, consumer="MEMO")
    require(not loc["render_eligible"] and not loc["publication_eligible"], "Unexpected location release")
    require(loc["status"] == "DRAFT_CONTEXT_ONLY", "Location authority changed")
    return {
        "schema": "schemin.postseason.empty_environment_concept.v1",
        "reference_id": reference_id, "shot_id": shot_id, "location_handle": handle,
        "status": "CANDIDATE_CINEMATIC_REFERENCE_REQUEST",
        "candidate_generation_permitted": True, "render_eligible": False,
        "publication_eligible": False, "world_writeback": False,
        "private_internal_review_only": True,
        "participants": [], "scores": None, "winner": None, "selected_challenge": None,
        "source_revision": manifest["source_revision"],
        "source_pins": manifest["source_pins"], "fixed_feature_handles": fixed,
        "prompt": prompt + " Hyperrealistic cinematic architectural photography, natural materials and convincing weathered construction; empty environment only. No graphic overlays or legible text. This is a reversible concept, not approved canon.",
        "actual_asset": None, "approved_reference": False,
        "required_after_generation": ["ARCHIVE_EXACT_BYTES_AND_SOURCE", "INSPECT_ACTUAL_PIXELS", "ATLAS_AND_VISUAL_APPROVAL_BEFORE_REUSE"],
        "note": "No official ESPN pairing, production trust enrollment or character mount required for an empty concept. Existing production and championship reveal holds are unchanged."
    }

def compile_empty_environment_batch():
    _, refs = load_previs()
    # Final-field and suite concepts remain internal; no publication or reveal permitted.
    return [compile_empty_environment_candidate(b["reference_id"])
            for group in ("arena_boards", "support_boards", "subordinate_boards", "heritage_boards")
            for b in refs[group]]

if __name__ == "__main__":
    if "--empty-concepts" in sys.argv:
        print(json.dumps(compile_empty_environment_batch(), indent=2))
        raise SystemExit(0)
    m, r = load_previs()
    for i in m["issues"]:
        for p in i["pages"]:
            compile_folio(p["folio_id"], manifest=m, references=r)
    print(json.dumps({"status": "PASS", "hydrated": sum(len(i["pages"]) for i in m["issues"]),
                      "release": "HOLD", "source_pins": len(m["source_pins"])}))
