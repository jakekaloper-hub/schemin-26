"""Read-only Playoff Island candidate context for Memo/Novel OS.

The active LOC resolver remains authoritative and rejects candidate geography.
This adapter is a separate explicit preproduction entry point, not promotion.
"""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[3]
POST = ROOT / "planning" / "postseason"
FOUNDATION = "PLAYOFF_ISLAND_HISTORICAL_CIVILIZATION_TERRAIN_2026-12-02.proposal.json"
ROUNDS = {"QF": 1, "SF": 2, "FINAL": 3}
PUBLIC_HISTORY = {"CHAMPIONS_WALK", "MUSEUM_TROPHY_HALL"}
EXTRA_FEATURES = {
    "CHAMPIONS_WALK::SUCCESSION_CORRIDOR": ("CHAMPIONS_WALK", "Chronological public champion inscriptions"),
    "MUSEUM_TROPHY_HALL::MATERIAL_ARCHIVE": ("MUSEUM_TROPHY_HALL", "Source-labelled historic material archive"),
    "CONTENDER_FORTRESS::QUALIFIER_CORRIDOR": ("CONTENDER_FORTRESS", "Restricted residential approach"),
    "BEACH_PAVILIONS::COMMON_TAVERN": ("BEACH_PAVILIONS", "Shared seasonal social space"),
    "LAST_FIELD_SUITES::PRESS_BALCONY": ("LAST_FIELD_SUITES", "Credentialed viewing area"),
    "FARRELL_SANCTUARY::QUIET_APPROACH": ("FARRELL_SANCTUARY", "Protected remembrance approach"),
}
SITING_ALIASES = {
    "CAND-POST-NEUTRAL-PUBLIC-LITTORAL-GATE": "CAUSEWAY_OUTER_GATE",
    "CAND-POST-MONUMENTAL-CAUSEWAY": "CAUSEWAY_RIDGE",
}

def _read(name):
    return json.loads((POST / name).read_text(encoding="utf-8"))

def _require(condition, message):
    if not condition:
        raise ValueError(message)

def _index(items, key):
    result = {x[key]: x for x in items}
    _require(len(result) == len(items), "Duplicate source identity: " + key)
    return result

def compile_postseason_candidate_packet(location_handle, story_year, *, consumer,
                                        after_round=None, team_slot=None):
    """Return candidate-only context, with a closed historical knowledge horizon.

    after_round is an explicitly completed historical round, never a forecast.
    2026 is pre-lock planning only here; live results belong to tournament_runtime.
    Personal recollections never follow merely from a team-slot identity.
    """
    _require(consumer in {"MEMO", "NOVEL", "ATLAS"}, "Unsupported consumer")
    _require(type(story_year) is int and 2015 <= story_year <= 2026, "Unsupported story year")
    _require(team_slot is None or (type(team_slot) is int and 1 <= team_slot <= 12), "Invalid team slot")
    _require(after_round is None or after_round in ROUNDS, "Unknown historical round")
    _require(story_year < 2026 or after_round is None, "2026 outcomes require tournament source lock")
    _require(isinstance(location_handle, str) and not location_handle.startswith("LOC-"), "Candidate handle required; use active LOC resolver separately")
    doc = _read(FOUNDATION)
    _require(doc["status"] == "DRAFT_NOT_CANON_PROMOTED", "Unexpected foundation authority")
    topo = _read("ISLAND_CAUSEWAY_TOPOLOGY.founder_v2.json")
    sites = _index(doc["location_deepening"], "node_id")
    arenas = _index(doc["arenas"], "candidate_venue_id")
    arena_by_node = _index(doc["arenas"], "node_id")
    heritage = _index(doc["heritage_sites"], "heritage_id")
    children = _index(doc["new_candidate_children"], "candidate_id")
    # Explicitly load only registered candidate architecture packets.
    architecture = {}
    for filename in ("IRON_QUARRY", "SALTWIND_STEPS", "BREAKWATER_GROUNDS", "CROWN_STAIR", "GROVE_STANDARDS", "LAST_FIELD"):
        packet = _read("architecture/" + filename + ".architecture.proposal.json")
        _require(packet["status"] == "CANDIDATE_DESIGN_NOT_CANON_OR_RENDER_RELEASE"
                 and packet["active_location_id"] is None
                 and packet["node_id"] not in architecture, "Invalid architecture authority")
        architecture[packet["node_id"]] = packet
    architectural_features = {f["handle"]: (p["node_id"], f)
                              for p in architecture.values() for f in p["features"]}
    _require(len(architectural_features) == sum(len(p["features"]) for p in architecture.values()),
             "Duplicate architectural feature handle")
    _require(set(architecture) == set(arena_by_node), "Incomplete six-arena architecture registry")
    for node, packet in architecture.items():
        _require(packet["venue_id"] == arena_by_node[node]["candidate_venue_id"]
                 and packet["round"] == arena_by_node[node]["round"], "Architecture source round mismatch")
    precinct = _read("architecture/INHABITED_PRECINCT.proposal.json")
    _require(precinct["status"] == "CANDIDATE_DESIGN_NOT_CANON_OR_RENDER_RELEASE", "Invalid precinct authority")
    support = _index(precinct["support_nodes"], "node_id")
    _require(set(support) == set(sites) - set(arena_by_node), "Incomplete support precinct")
    precinct_children = _index(precinct["children"], "candidate_id")
    precinct_heritage = _index(precinct["heritage"], "heritage_id")
    _require(set(precinct_children) == set(children) and set(precinct_heritage) == set(heritage),
             "Precinct source identity mismatch")
    support_features = {f["handle"]: (p["node_id"], f) for p in support.values() for f in p["features"]}
    child_features = {f["handle"]: (p["candidate_id"], f) for p in precinct_children.values() for f in p["features"]}
    heritage_features = {p["feature"]["handle"]: p["heritage_id"] for p in precinct_heritage.values()}
    all_feature_keys = list(architectural_features) + list(support_features) + list(child_features) + list(heritage_features)
    _require(len(set(all_feature_keys)) == len(all_feature_keys), "Duplicate precinct feature handle")
    fixtures = doc["fixture_draw_trace_index"]
    census = doc["annual_census"]
    if after_round is not None:
        _require(any(f["year"] == story_year and f["round"] == after_round for f in fixtures),
                 "Round did not exist in this historical season")
    def visible(f):
        return f["year"] < story_year or (
            f["year"] == story_year and after_round is not None
            and ROUNDS[f["round"]] <= ROUNDS[after_round])
    past = [f for f in fixtures if visible(f)]
    visible_ids = {f["fixture_id"] for f in past}
    inscriptions = [c for c in doc["championship_inscriptions"] if c["fixture_id"] in visible_ids]
    handle = location_handle
    feature = None
    heritage_record = None
    node_id = None
    parent = None
    child_packet = None
    if handle == "CAND-POST-CHAMPIONSHIP-ISLAND":
        record = {"name": "Championship Island", "candidate_id": handle, "kind": "PRECINCT"}
    else:
        if handle in SITING_ALIASES:
            node_id = SITING_ALIASES[handle]
        elif handle in arenas:
            node_id = arenas[handle]["node_id"]
        elif handle in sites:
            node_id = handle
        elif handle in children:
            child = children[handle]
            node_id = child["parent_node"]
            feature = {"handle": handle, "purpose": child["purpose"], "status": "NEW_CANDIDATE_ONLY"}
            child_packet = precinct_children[handle]
        elif handle in support_features and story_year == 2026:
            node_id, feature = support_features[handle]
            feature = {**feature, "purpose": feature["civilization"], "access": feature["access"].upper()}
        elif handle in child_features and story_year == 2026:
            child_id, feature = child_features[handle]
            child_packet = precinct_children[child_id]
            node_id = child_packet["parent_node"]
            feature = {**feature, "purpose": feature["civilization"], "access": feature["access"].upper()}
        elif handle in heritage_features and story_year == 2026:
            heritage_record = heritage[heritage_features[handle]]
            feature = precinct_heritage[heritage_record["heritage_id"]]["feature"]
        elif handle in architectural_features and story_year == 2026:
            node_id, feature = architectural_features[handle]
            feature = {**feature, "purpose": feature["civilization"]}
        elif handle in EXTRA_FEATURES:
            node_id, purpose = EXTRA_FEATURES[handle]
            feature = {"handle": handle, "purpose": purpose, "status": "PROPOSED_CHILD_FEATURE_NOT_LOC"}
        else:
            for arena in arenas.values():
                for candidate in arena["feature_handles"]:
                    if candidate["handle"] == handle:
                        node_id, feature = arena["node_id"], candidate
            if handle in heritage:
                heritage_record = heritage[handle]
            else:
                for candidate in heritage.values():
                    if candidate.get("existing_candidate_alias") == handle:
                        heritage_record = candidate
        if heritage_record:
            record = {"name": heritage_record["name"], "kind": "HERITAGE",
                      "candidate_id": heritage_record["heritage_id"],
                      "status": heritage_record["status"], "bracket_eligible": False}
            if story_year == 2026:
                record["layers"] = heritage_record["layers"]
                record["heritage_depth"] = precinct_heritage[heritage_record["heritage_id"]]
        else:
            _require(node_id in sites, "Unknown or ambiguous candidate handle")
            parent = sites[node_id]
            record = {"name": parent["name"], "kind": "TOPOLOGY_NODE", "node_id": node_id}
            if story_year == 2026:
                record.update({"layers": parent["existing_three_layers"],
                               "civilization": parent["deepening"], "memo_scene_use": parent["memo_scene_use"]})
    if story_year == 2026 and node_id in support:
        record["precinct"] = support[node_id]
        if child_packet:
            record["subordinate"] = child_packet
    arena = arena_by_node.get(node_id)
    if arena:
        built = story_year >= arena["first_proposed_appearance"]
        record.update({"venue_candidate_id": arena["candidate_venue_id"], "round": arena["round"],
                       "era_availability": "PROPOSED_BUILT" if built else "NOT_YET_BUILT"})
        if built:
            record["physical_terrain"] = arena["physical_terrain"]
            record["immutable_axis"] = arena["immutable_axis"]
            if story_year == 2026:
                record["feature_handles"] = arena["feature_handles"]
                record["challenge_shortlist"] = arena["existing_challenge_adaptations"]
                record["challenge_status"] = "ADVISORY_ONLY_REQUIRES_PHYSICAL_FIT_TECH_AND_CERTIFIED_DRAW"
                if node_id in architecture:
                    arch = architecture[node_id]
                    record["architecture"] = {
                        "identity": arch["identity"], "geometry": arch["geometry"],
                        "features": arch["features"], "internal_links": arch["internal_links"],
                        "external_interfaces": arch["external_interfaces"],
                        "environmental_states": arch["environmental_states"],
                        "camera_packets": arch["camera_packets"],
                        "challenge_shortlist": arch["challenge_shortlist"],
                        "historical_traces": [t for t in arch["historical_traces"] if t["fixture_id"] in visible_ids],
                        "status": arch["status"],
                    }
                    record["feature_handles"] = [
                        {**f, "purpose": f["civilization"]} for f in arch["features"]
                    ]
        else:
            record["physical_terrain"] = None
            record["immutable_axis"] = None
    elif story_year < 2026:
        record["era_availability"] = "SUPPORT_LOCATION_ERA_NOT_FULLY_VERIFIED"
    record["feature"] = feature if story_year == 2026 else None
    record["active_location_id"] = None
    record["coordinates"] = None
    record["access_status"] = "HOLD_ATLAS_PROMOTION_AND_EVENT_ADMISSION"
    record["route_candidates"] = [e for e in topo["edges"] if node_id and (e["from"] == node_id or e["to"] == node_id)] if story_year == 2026 else []
    if node_id in {"FARRELL_SANCTUARY", "EMERGENCY_PIER", "UTILITY_PLANT", "CONTENDER_FORTRESS", "BYE_HOUSE", "LAST_FIELD_SUITES"}:
        record["access_status"] = "HOLD_RESTRICTED_ACCESS"
    if arena and arena["candidate_venue_id"] == "CAND-POST-LAST-FIELD":
        record["access_status"] = "HOLD_CHAMPIONSHIP_REVEAL_AND_ATLAS"
    if story_year == 2026 and feature and feature.get("access") not in {None, "PUBLIC"}:
        record["feature_access_status"] = "HOLD_RESTRICTED_FEATURE_ACCESS"
        # Championship reveal dominates every child-feature restriction.
        if not (arena and arena["candidate_venue_id"] == "CAND-POST-LAST-FIELD"):
            record["access_status"] = "HOLD_RESTRICTED_FEATURE_ACCESS"
    if node_id == "LAST_FIELD_SUITES" or (node_id == "CHAMPIONS_WALK" and handle.endswith("::FINAL_APPROACH")):
        record["access_status"] = "HOLD_CHAMPIONSHIP_REVEAL_AND_ATLAS"
    if heritage_record:
        record["access_status"] = "HOLD_HERITAGE_RESTRICTIONS"
    if child_packet:
        record["subordinate_access_status"] = "HOLD_PARENT_AND_EVENT_AUTHORIZATION"
    history = [f for f in past if arena and f["venue_id"] == arena["candidate_venue_id"]]
    if node_id == "MUSEUM_TROPHY_HALL":
        history = past
    if node_id in PUBLIC_HISTORY:
        display = inscriptions
    elif feature and handle.endswith("::CHAMPIONSHIP_ARCADE") and arena:
        display = inscriptions
    else:
        display = []
    lineage = _read("ESPN_OWNER_LINEAGE_2015_2026.proposal.json")
    _require(lineage["status"] == "SOURCE_EVIDENCE_RECONCILED_CANDIDATE_NOT_PERSONAL_WORLD_CANON",
             "Unexpected owner-lineage authority")
    owner_rows = {(r["year"], r["historical_team_slot"]): r for r in lineage["team_season_evidence"]}
    _require(len(owner_rows) == 144, "Incomplete or duplicate owner evidence")
    current_by_slot = _index(lineage["current_roster"], "current_slot")
    def owner_evidence(year, slot):
        r = owner_rows[(year, slot)]
        return {"evidence": r["evidence"], "character_id": r["character_id"],
                "possible_character_id": r["possible_character_id"],
                "prior_reported_owner_group": r["prior_reported_owner_group"],
                "stable_member_id_join": r["stable_member_id_join"],
                "retired_owner": next(({"retired_owner_id": x["retired_owner_id"], "display_name": x["display_name"],
                                         "status": x["status"], "principal_pov_eligible": False,
                                         "attribution_source": r.get("retired_owner_attribution_source")}
                                        for x in lineage.get("retired_owner_registry", [])
                                        if x["retired_owner_id"] == r.get("retired_owner_id")), None)}
    retired_by_id = _index(lineage.get("retired_owner_registry", []), "retired_owner_id")
    # These are editorial attribution fields, not in-world plaque wording or personal recollection.
    fixture_owner_context = [{"fixture_id": f["fixture_id"], "year": f["year"],
                              "winner": owner_evidence(f["year"], f["winner"]["team_slot"]),
                              "loser": owner_evidence(f["year"], f["loser"]["team_slot"])}
                             for f in history]
    title_owner_context = [{"year": c["year"], "fixture_id": c["fixture_id"],
                            "owner": owner_evidence(c["year"], c["slot"])} for c in display]
    character_familiarity = None
    familiarity = None
    if team_slot is not None:
        prior = [a for a in census if a["year"] < story_year]
        qualifiers = [{"year": a["year"], **q} for a in prior for q in a["qualifiers"] if q["slot"] == team_slot]
        nonqualifiers = [a["year"] for a in prior if team_slot in a["initial_beach_slots"]]
        visits = {}
        for q in qualifiers:
            for venue in q["venue_ids"]:
                visits[venue] = visits.get(venue, 0) + 1
        # Prior completed seasons only; do not reveal final current-year finish or future qualifier data.
        familiarity = {"team_slot": team_slot, "as_of_prior_completed_seasons": True,
                       "qualification_count": len(qualifiers), "initial_beach_eligibility_count": len(nonqualifiers),
                       "qualifications": qualifiers, "nonqualification_years": nonqualifiers,
                       "venue_visit_counts": visits,
                       "conditional_beach_eligibility_seasons": len(nonqualifiers) + sum(q["finish"] != "CHAMPION" for q in qualifiers),
                       "current_year_admission": "UNKNOWN_2026_SOURCE_LOCK" if story_year == 2026 else "NOT_INFERRED_FROM_FAMILIARITY",
                       "personal_memory_eligible": False, "actual_beach_attendance_verified": False,
                       "owner_identity_status": "UNVERIFIED_HISTORICAL_SLOT"}
    if team_slot is not None:
        current_character = current_by_slot[team_slot]["character_id"]
        owned = [r for r in owner_rows.values()
                 if r["year"] < story_year and r["character_id"] == current_character]
        qualifications = [q for q in lineage["qualification_attribution"]
                          if q["year"] < story_year and q["character_id"] == current_character]
        possible = [q for q in lineage["qualification_attribution"]
                    if q["year"] < story_year and q["possible_character_id"] == current_character]
        account = [q for q in qualifications if q["owner_evidence"] == "ESPN_PRIMARY_MEMBER_ID_MATCH"]
        named = [q for q in qualifications if q["owner_evidence"] == "LEGACY_OWNER_NAME_CORROBORATED"]
        initial = [r["year"] for r in owned if r["historical_team_slot"] in
                   next(s["initial_beach_slots"] for s in census if s["year"] == r["year"])]
        venue_counts = {}
        for q in qualifications:
            for v in q["venue_ids"]:
                venue_counts[v] = venue_counts.get(v, 0) + 1
        character_familiarity = {
            "character_id": current_character, "current_slot_selector": team_slot,
            "prior_completed_seasons_only": True,
            "account_verified_qualifications": len(account),
            "legacy_name_corroborated_qualifications": len(named),
            "documented_qualifications": len(qualifications),
            "possible_additional_qualifications": len(possible),
            "account_verified_title_years": [q["year"] for q in account if q["finish"] == "CHAMPION"],
            "legacy_name_corroborated_title_years": [q["year"] for q in named if q["finish"] == "CHAMPION"],
            "possible_title_years": [q["year"] for q in possible if q["finish"] == "CHAMPION"],
            "qualifications": qualifications, "proposed_venue_history_counts": venue_counts,
            "documented_initial_beach_eligibility_years": initial,
            "conditional_beach_eligibility_seasons": len(initial) + sum(q["finish"] != "CHAMPION" for q in qualifications),
            "actual_beach_attendance_verified": False, "personal_memory_eligible": False,
            "current_year_admission": "NOT_INFERRED_FROM_HISTORICAL_OWNERSHIP"}
        familiarity["classification"] = "HISTORICAL_TEAM_SLOT_ONLY_NOT_PERSONAL_OWNER_HISTORY"
    reconciliation = _read("ATLAS_GEOGRAPHY_RECONCILIATION_V2.proposal.json")
    _require(reconciliation["status"] == "CANDIDATE_RECONCILIATION_NOT_PROMOTED"
             and reconciliation["canon_promotion"] is False and not reconciliation["world_writes"],
             "Unexpected geography reconciliation authority")
    if story_year == 2026:
        if node_id:
            geo = next((x for x in reconciliation["nodes"] if x["node_id"] == node_id), None)
            _require(geo is not None and geo["active_location_id"] is None, "Missing candidate geography")
            record["atlas_reconciliation"] = {
                "candidate_position": geo["abstract_position"], "position_source": geo["position_source"],
                "coordinate_warning": geo["coordinate_warning"], "status": geo["status"],
                "proposed_location_id": geo["proposed_location_id"], "travel_authorized": False}
            if node_id in {"ISLAND_ENTRY_CHECK", "CAUSEWAY_RIDGE", "CAUSEWAY_OUTER_GATE", "MAINLAND_PUBLIC_LITTORAL"}:
                record["atlas_reconciliation"]["credential_policy"] = reconciliation["credential_policy"]
            if node_id == "CONTENDER_FORTRESS":
                record["atlas_reconciliation"]["service_resolution"] = reconciliation["fortress_service_resolution"]
            if node_id == "LAST_FIELD":
                record["atlas_reconciliation"]["supersession"] = reconciliation["last_field_supersession"]
        elif heritage_record:
            record["atlas_reconciliation"] = next(x for x in reconciliation["heritage_contexts"]
                                                   if x["heritage_id"] == heritage_record["heritage_id"])
    return {"schema": "schemin.postseason.candidate_location_context.v1", "consumer": consumer,
            "status": "DRAFT_CONTEXT_ONLY", "story_year": story_year, "after_round": after_round,
            "location": record, "historical_fixture_context": history, "champion_inscriptions": display,
            "familiarity": familiarity, "character_familiarity": character_familiarity,
            "fixture_owner_context": fixture_owner_context, "title_owner_context": title_owner_context,
            "provenance": {"foundation": FOUNDATION,
                "sports": "ESPN_FLAIM_HISTORICAL_RECORD", "physical_history": "FICTIONAL_CANDIDATE_UNPROMOTED"},
            "memorial_rule": "Protected remembrance; no unsupported biography or trophy naming date",
            "technology_status": "HOLD_WORLD_TECH_RATIFICATION",
            "personal_memory_eligible": False, "render_eligible": False, "publication_eligible": False,
            "active_world_writeback": False}
