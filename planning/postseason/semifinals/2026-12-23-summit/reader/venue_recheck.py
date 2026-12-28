"""Read-only Week 16.2 venue checks while official selections are held."""
import copy
import json
import re
from pathlib import Path

here = Path(__file__).resolve().parent
gates = json.loads((here.parent / "VENUE_CONTEST_GATES.json").read_text())
crown, grove = gates["fixtures"]
blocked_terms = re.compile(r'\b(official draw|selected by lot|broadcast live|live feed|Crown Wrestling Ladder|Midnight Flag Heist|Crown Stair Gauntlet|Hidden Standards)\b', re.I)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify(d):
    require(d["selection"] is None and not d["render_authorized"] and not d["release_eligible"], "hold changed")
    require(d["gate_states"]["official_draw_selected"] is None, "draw selected")
    pages = {p["id"]: p for p in d["pages"]}
    require(len(pages) == len(d["pages"]) == 37 and len(d["paths"]) == 4, "scope")
    require(set(pages) == set().union(*d["paths"].values()), "unreachable treatment")
    count = bindings = hits = 0
    for p in pages.values():
        n = p["slot"]
        require(not blocked_terms.search(" ".join(p["exact_static_copy"])), "copy review " + p["id"])
        for shot in p["shots"]:
            items = shot.get("feature_bindings", [])
            keys = [b["key"] for b in items]
            require(keys == shot.get("feature_keys", []), "binding mismatch " + shot["beat_id"])
            count += 1
            bindings += len(items)
            if shot["contact"]:
                hits += 1
                venue = crown if 6 <= n <= 13 else grove if 18 <= n <= 24 else None
                require(venue and len(items) == 1 and keys[0] in venue["contact_features"] and
                        items[0]["candidate_venues"] == [venue["candidate_id"]], "contact " + shot["beat_id"])
    require((count, bindings, hits) == (109, 87, 19), "aggregate")
    for route, ids in d["paths"].items():
        require([pages[i]["slot"] for i in ids] == list(range(1, 31)), route)
        shots = [s for i in ids for s in pages[i]["shots"]]
        require(len(shots) == 88 and sum(s["contact"] for s in shots) == 17, route)
        require(ids[27] == "LB-C-" + route, "admission mismatch " + route)


if __name__ == "__main__":
    original = json.loads((here / "contract.json").read_text())
    verify(original)
    for fault in ("unsafe surface", "wrong venue", "draw claim", "wrong admission"):
        draft = copy.deepcopy(original)
        shot = next(s for p in draft["pages"] for s in p["shots"] if s["contact"])
        if fault == "unsafe surface":
            shot["feature_keys"] = ["STAIR_EDGE"]
            shot["feature_bindings"][0]["key"] = "STAIR_EDGE"
        elif fault == "wrong venue":
            shot["feature_bindings"][0]["candidate_venues"] = [grove["candidate_id"]]
        elif fault == "draw claim":
            draft["pages"][0]["exact_static_copy"].append("Official draw")
        else:
            paths = list(draft["paths"].values())
            paths[0][27], paths[1][27] = paths[1][27], paths[0][27]
        try:
            verify(draft)
        except ValueError:
            continue
        raise RuntimeError("missed " + fault)
    print("PASS • 37 treatments, 4 paths, 19 contact shots, 4 negative controls")
