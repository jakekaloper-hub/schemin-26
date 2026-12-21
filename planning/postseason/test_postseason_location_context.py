#!/usr/bin/env python3
"""Regression tests for the read-only postseason location consumer contract."""
import sys
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "world" / "location-control-plane" / "adapters"))
from postseason_candidate_adapter import compile_postseason_candidate_packet as query, _read

class IslandCandidateTest(unittest.TestCase):
    def q(self, handle, year=2026, **kwargs):
        return query(handle, year, consumer="MEMO", **kwargs)

    def test_eleven_champions(self):
        x = self.q("CHAMPIONS_WALK::SUCCESSION_CORRIDOR")
        self.assertEqual(len(x["champion_inscriptions"]), 11)
        self.assertEqual(x["champion_inscriptions"][-1]["team_name"], "The Immortal")

    def test_temporal_champion_cutoff(self):
        self.assertEqual(len(self.q("CHAMPIONS_WALK", 2025)["champion_inscriptions"]), 10)
        self.assertEqual(len(self.q("CHAMPIONS_WALK", 2025, after_round="SF")["champion_inscriptions"]), 10)
        self.assertEqual(len(self.q("CHAMPIONS_WALK", 2025, after_round="FINAL")["champion_inscriptions"]), 11)
        self.assertEqual(self.q("CHAMPIONS_WALK", 2015)["champion_inscriptions"], [])

    def test_all_fixtures_and_traces(self):
        x = self.q("MUSEUM_TROPHY_HALL::MATERIAL_ARCHIVE")
        self.assertEqual(len(x["historical_fixture_context"]), 56)
        self.assertEqual(len({f["proposed_trace"]["id"] for f in x["historical_fixture_context"]}), 56)

    def test_arena_history(self):
        counts = {"IRON_QUARRY": 9, "SALTWIND_STEPS": 9, "BREAKWATER_GROUNDS": 5,
                  "CROWN_STAIR": 11, "GROVE_STANDARDS": 11, "LAST_FIELD": 11}
        for handle, count in counts.items():
            self.assertEqual(len(self.q(handle)["historical_fixture_context"]), count)

    def test_slot_familiarity_and_no_personal_inference(self):
        x = self.q("CONTENDER_FORTRESS::QUALIFIER_CORRIDOR", team_slot=12)["familiarity"]
        self.assertEqual(x["qualification_count"], 10)
        self.assertFalse(x["personal_memory_eligible"])
        self.assertFalse(x["actual_beach_attendance_verified"])
        y = self.q("BEACH_PAVILIONS::COMMON_TAVERN", team_slot=6)["familiarity"]
        self.assertEqual(y["initial_beach_eligibility_count"], 9)
        self.assertEqual(y["conditional_beach_eligibility_seasons"], 11)

    def test_early_year_no_future_familiarity(self):
        x = self.q("CHAMPIONS_WALK", 2015, team_slot=12)["familiarity"]
        self.assertEqual(x["qualification_count"], 0)
        self.assertEqual(x["qualifications"], [])

    def test_unbuilt_venue_and_old_tech(self):
        x = self.q("BREAKWATER_GROUNDS", 2018)["location"]
        self.assertEqual(x["era_availability"], "NOT_YET_BUILT")
        self.assertIsNone(x["physical_terrain"])
        x = self.q("CAND-POST-GROVE", 2018)["location"]
        self.assertNotIn("challenge_shortlist", x)
        self.assertNotIn("feature_handles", x)

    def test_candidate_firewall(self):
        for handle in ["LOC-LEAGUE-ARCHIVE", "CAND-CHAMP-LAST-FIELD", "FAKE"]:
            with self.assertRaises(ValueError):
                self.q(handle)
        for invalid in [0, 13, True]:
            with self.assertRaises(ValueError):
                self.q("LOSERS_BEACH", team_slot=invalid)

    def test_no_live_2026_or_nonexistent_round(self):
        with self.assertRaises(ValueError):
            self.q("LAST_FIELD", 2026, after_round="FINAL")
        with self.assertRaises(ValueError):
            self.q("CROWN_STAIR", 2015, after_round="QF")

    def test_all_nodes_and_heritage(self):
        doc = _read("PLAYOFF_ISLAND_HISTORICAL_CIVILIZATION_TERRAIN_2026-12-02.proposal.json")
        for loc in doc["location_deepening"]:
            x = self.q(loc["node_id"])
            self.assertIsNone(x["location"]["active_location_id"])
            self.assertFalse(x["render_eligible"])
        for heritage in doc["heritage_sites"]:
            x = self.q(heritage["heritage_id"])
            self.assertFalse(x["location"]["bracket_eligible"])
        for child in doc["new_candidate_children"]:
            self.assertEqual(self.q(child["candidate_id"])["location"]["node_id"], child["parent_node"])

    def test_feature_and_alias(self):
        x = self.q("CAND-POST-IRON-QUARRY::LOWER_QUARRY_SHELF")
        self.assertEqual(x["location"]["node_id"], "IRON_QUARRY")
        self.assertEqual(x["location"]["feature"]["status"], "PROPOSED_CHILD_FEATURE_NOT_LOC")
        self.assertEqual(self.q("CAND-POST-MONUMENTAL-CAUSEWAY")["location"]["node_id"], "CAUSEWAY_RIDGE")

    def test_restrictions_and_round(self):
        self.assertEqual(self.q("LAST_FIELD")["location"]["access_status"], "HOLD_CHAMPIONSHIP_REVEAL_AND_ATLAS")
        self.assertEqual(self.q("FARRELL_SANCTUARY")["location"]["access_status"], "HOLD_RESTRICTED_ACCESS")
        x = self.q("CROWN_STAIR", 2025, after_round="SF")
        self.assertEqual(len(x["historical_fixture_context"]), 11)
        self.assertFalse(x["publication_eligible"])

    def test_iron_quarry_architecture_feature_binding(self):
        x = self.q("CAND-POST-IRON-QUARRY::WEST_READY_ROOM")
        self.assertEqual(x["location"]["feature"]["access"], "CONTESTANT")
        self.assertEqual(x["location"]["access_status"], "HOLD_RESTRICTED_FEATURE_ACCESS")
        self.assertEqual(len(x["location"]["architecture"]["features"]), 20)
        self.assertEqual(len(x["location"]["architecture"]["historical_traces"]), 9)
        self.assertFalse(x["render_eligible"])
        with self.assertRaises(ValueError):
            self.q("CAND-POST-IRON-QUARRY::WEST_READY_ROOM", 2018)
        historical = self.q("IRON_QUARRY", 2018)
        self.assertNotIn("architecture", historical["location"])
        self.assertEqual(len(historical["historical_fixture_context"]), 1)

    def test_saltwind_architecture_feature_binding(self):
        x = self.q("CAND-POST-SALTWIND::WINDWARD_PARAPET")
        self.assertEqual(x["location"]["feature"]["access"], "RESTRICTED")
        self.assertEqual(x["location"]["access_status"], "HOLD_RESTRICTED_FEATURE_ACCESS")
        self.assertEqual(len(x["location"]["architecture"]["features"]), 20)
        self.assertEqual(len(x["location"]["architecture"]["historical_traces"]), 9)
        self.assertFalse(x["render_eligible"])
        with self.assertRaises(ValueError):
            self.q("CAND-POST-SALTWIND::WINDWARD_PARAPET", 2018)

    def test_all_six_architecture_bindings(self):
        counts = {"IRON_QUARRY": 9, "SALTWIND_STEPS": 9, "BREAKWATER_GROUNDS": 5,
                  "CROWN_STAIR": 11, "GROVE_STANDARDS": 11, "LAST_FIELD": 11}
        trace_ids = set()
        for node, count in counts.items():
            a = self.q(node)
            arch = a["location"]["architecture"]
            self.assertGreaterEqual(len(arch["features"]), 20)
            self.assertEqual(len(arch["historical_traces"]), count)
            trace_ids.update(x["trace_id"] for x in arch["historical_traces"])
            self.assertFalse(a["render_eligible"])
            self.assertFalse(a["publication_eligible"])
            self.assertIsNone(a["location"]["active_location_id"])
            for f in arch["features"]:
                m = self.q(f["handle"])
                n = query(f["handle"], 2026, consumer="NOVEL")
                z = query(f["handle"], 2026, consumer="ATLAS")
                self.assertEqual(m["location"]["node_id"], node)
                self.assertEqual(m["location"]["feature"]["handle"], f["handle"])
                self.assertEqual(m["location"], n["location"])
                self.assertEqual(m["location"], z["location"])
                if node == "LAST_FIELD":
                    self.assertEqual(m["location"]["access_status"], "HOLD_CHAMPIONSHIP_REVEAL_AND_ATLAS")
                if f["access"] != "PUBLIC":
                    self.assertEqual(m["location"]["feature_access_status"], "HOLD_RESTRICTED_FEATURE_ACCESS")
            older = self.q(node, 2025)
            self.assertNotIn("architecture", older["location"])
        self.assertEqual(len(trace_ids), 56)

    def test_championship_arcade_and_no_feature_reveal_bypass(self):
        a = self.q("CAND-POST-LAST-FIELD::CHAMPIONSHIP_ARCADE")
        self.assertEqual(len(a["champion_inscriptions"]), 11)
        self.assertEqual(a["location"]["access_status"], "HOLD_CHAMPIONSHIP_REVEAL_AND_ATLAS")
        self.assertEqual(self.q("CAND-POST-LAST-FIELD::WEST_READY_ROOM")["location"]["access_status"],
                         "HOLD_CHAMPIONSHIP_REVEAL_AND_ATLAS")
        self.assertFalse(a["publication_eligible"])
        with self.assertRaises(ValueError):
            self.q("CAND-POST-LAST-FIELD::WEST_READY_ROOM", 2018)

    def test_inhabited_precinct_coverage_and_interfaces(self):
        p = _read("architecture/INHABITED_PRECINCT.proposal.json")
        edges = _read("ISLAND_CAUSEWAY_TOPOLOGY.founder_v2.json")["edges"]
        seen = set()
        self.assertEqual(len(p["support_nodes"]), 17)
        for n in p["support_nodes"]:
            self.assertEqual(self.q(n["node_id"])["location"]["precinct"], n)
            fs = {f["handle"]: f for f in n["features"]}
            for f in n["features"]:
                self.assertTrue(f["physical"] and f["civilization"] and f["memory"])
                self.assertNotIn(f["handle"], seen)
                seen.add(f["handle"])
                m = self.q(f["handle"])
                self.assertEqual(m["location"], query(f["handle"], 2026, consumer="ATLAS")["location"])
                self.assertEqual(m["location"], query(f["handle"], 2026, consumer="NOVEL")["location"])
                self.assertFalse(m["publication_eligible"])
            expected = {(e["id"], mode) for e in edges if n["node_id"] in (e["from"], e["to"]) for mode in e["modes"]}
            self.assertEqual(expected, {(e["edge_id"], e["mode"]) for e in n["external_interfaces"]})
            for e in n["external_interfaces"]:
                self.assertEqual(fs[e["feature_handle"]]["access"], e["mode"])
            self.assertNotIn("precinct", self.q(n["node_id"], 2025)["location"])
        self.assertEqual(len(seen), p["counts"]["support_features"])

    def test_subordinates_and_heritage_no_new_routes(self):
        p = _read("architecture/INHABITED_PRECINCT.proposal.json")
        for c in p["children"]:
            self.assertEqual(self.q(c["candidate_id"])["location"]["subordinate"], c)
            self.assertEqual(c["route_ids"], [])
            for f in c["features"]:
                z = self.q(f["handle"])
                self.assertEqual(z["location"]["node_id"], c["parent_node"])
                self.assertEqual(z["location"]["feature"]["handle"], f["handle"])
                self.assertFalse(z["render_eligible"])
        for h in p["heritage"]:
            z = self.q(h["feature"]["handle"])
            self.assertEqual(z["location"]["access_status"], "HOLD_HERITAGE_RESTRICTIONS")
            self.assertFalse(z["location"]["bracket_eligible"])
            self.assertEqual(z["location"]["route_candidates"], [])
            self.assertEqual(h["route_ids"], [])

    def test_hospitality_and_championship_reveal(self):
        self.assertEqual(self.q("LAST_FIELD_SUITES::PRESS_BALCONY")["location"]["access_status"],
                         "HOLD_CHAMPIONSHIP_REVEAL_AND_ATLAS")
        self.assertEqual(self.q("CHAMPIONS_WALK::FINAL_APPROACH")["location"]["access_status"],
                         "HOLD_CHAMPIONSHIP_REVEAL_AND_ATLAS")
        self.assertEqual(len(self.q("CHAMPIONS_WALK::SUCCESSION_CORRIDOR")["champion_inscriptions"]), 11)
        self.assertEqual(len(self.q("CHAMPIONS_WALK::SUCCESSION_CORRIDOR", 2025)["champion_inscriptions"]), 10)
        p = _read("architecture/INHABITED_PRECINCT.proposal.json")
        self.assertEqual([x["count"] for x in p["occupancy"]["conditional_noncontenders"]], [5,8,10,11])
        self.assertIsNone(p["occupancy"]["actual_attendance"])
        self.assertIsNone(p["occupancy"]["room_assignments_2026"])
        self.assertFalse(self.q("BEACH_PAVILIONS::COMMON_TAVERN", team_slot=6)["personal_memory_eligible"])
        with self.assertRaises(ValueError):
            self.q("BEACH_PAVILIONS::CABANA_ROW", 2018)

    def test_espn_owner_lineage_coverage(self):
        p = _read("ESPN_OWNER_LINEAGE_2015_2026.proposal.json")
        rows = {(r["year"], r["historical_team_slot"]): r for r in p["team_season_evidence"]}
        self.assertEqual(len(rows), 144)
        self.assertEqual(sum(r["stable_member_id_join"] for r in rows.values()), 72)
        self.assertEqual(len(p["qualification_attribution"]), 67)
        self.assertEqual(len(p["championship_attribution"]), 11)
        self.assertEqual(len(p["character_profiles"]), 12)
        self.assertEqual(rows[(2015,10)]["character_id"], "CHAR-JORDAN-HOLLINGSHEAD")
        self.assertEqual(rows[(2016,10)]["character_id"], "CHAR-JORDAN-HOLLINGSHEAD")
        self.assertEqual(rows[(2019,3)]["evidence"], "LEGACY_DIFFERENT_REPORTED_OWNER")
        self.assertIsNone(rows[(2019,3)]["character_id"])
        self.assertEqual(rows[(2021,5)]["evidence"], "ESPN_DIFFERENT_PRIMARY_ACCOUNT")
        self.assertIsNone(rows[(2021,5)]["character_id"])
        self.assertEqual(rows[(2024,11)]["evidence"], "ESPN_DIFFERENT_PRIMARY_ACCOUNT")
        self.assertEqual(rows[(2025,11)]["character_id"], "CHAR-BEN-WHIPPLE")

    def test_personal_titles_not_inherited_from_slot(self):
        duck = self.q("CHAMPIONS_WALK", team_slot=12)
        self.assertEqual(duck["familiarity"]["qualification_count"], 10)
        c = duck["character_familiarity"]
        self.assertEqual(c["account_verified_title_years"], [2023])
        self.assertEqual(c["possible_title_years"], [2017])
        self.assertFalse(c["personal_memory_eligible"])
        for year in (2015, 2019, 2021):
            r = next(x for x in duck["title_owner_context"] if x["year"] == year)
            self.assertIsNone(r["owner"]["character_id"])
        dk = self.q("CONTENDER_FORTRESS", team_slot=5)["character_familiarity"]
        self.assertEqual(dk["account_verified_title_years"], [])
        self.assertEqual(dk["legacy_name_corroborated_title_years"], [])
        self.assertEqual(dk["documented_qualifications"], 1)
        ben = self.q("LOSERS_BEACH", team_slot=11)["character_familiarity"]
        self.assertEqual(ben["documented_qualifications"], 1)
        self.assertFalse(ben["actual_beach_attendance_verified"])

    def test_owner_context_temporal_cutoff(self):
        a = self.q("CHAMPIONS_WALK", 2025, team_slot=8)
        self.assertEqual(len(a["title_owner_context"]), 10)
        self.assertNotIn(2025, a["character_familiarity"]["account_verified_title_years"])
        b = self.q("MUSEUM_TROPHY_HALL", 2015, team_slot=8)
        self.assertEqual(b["fixture_owner_context"], [])
        self.assertEqual(b["character_familiarity"]["documented_qualifications"], 0)
        c = self.q("MUSEUM_TROPHY_HALL")
        self.assertEqual(len(c["fixture_owner_context"]), 56)
        self.assertFalse(c["personal_memory_eligible"])

    def test_retired_champions_preserved(self):
        a = self.q("CHAMPIONS_WALK", 2026, team_slot=5)
        titles = {x["year"]: x["owner"] for x in a["title_owner_context"]}
        self.assertEqual(titles[2015]["retired_owner"]["display_name"], "Robert Gordon")
        self.assertEqual(titles[2021]["retired_owner"]["display_name"], "Johnny Dewar")
        for year in (2015, 2021):
            self.assertIsNone(titles[year]["character_id"])
            self.assertFalse(titles[year]["retired_owner"]["principal_pov_eligible"])
        self.assertEqual(a["character_familiarity"]["account_verified_title_years"], [])
        self.assertEqual(a["character_familiarity"]["legacy_name_corroborated_title_years"], [])
        b = self.q("CHAMPIONS_WALK", 2021)
        self.assertFalse(any(x["year"] == 2021 for x in b["title_owner_context"]))

    def test_geography_reconciliation_candidate_only(self):
        p = _read("ATLAS_GEOGRAPHY_RECONCILIATION_V2.proposal.json")
        t = _read("ISLAND_CAUSEWAY_TOPOLOGY.founder_v2.json")
        self.assertEqual({n["node_id"] for n in p["nodes"]}, {n["id"] for n in t["nodes"]})
        self.assertEqual(len(p["nodes"]), 23)
        self.assertEqual(len(p["existing_edges"]), 45)
        self.assertEqual(len(p["heritage_contexts"]), 9)
        self.assertEqual(p["world_writes"], [])
        self.assertFalse(p["canon_promotion"])
        for node in p["nodes"]:
            a = self.q(node["node_id"])
            self.assertIsNone(a["location"]["active_location_id"])
            self.assertIsNone(a["location"]["coordinates"])
            self.assertEqual(a["location"]["atlas_reconciliation"]["candidate_position"], node["abstract_position"])
            self.assertFalse(a["location"]["atlas_reconciliation"]["travel_authorized"])
            self.assertFalse(a["publication_eligible"])
            self.assertNotIn("atlas_reconciliation", self.q(node["node_id"], 2025)["location"])
        for h in p["heritage_contexts"]:
            self.assertIsNone(h["parent_location_id"])
            self.assertEqual(h["route_ids"], [])
            self.assertFalse(self.q(h["heritage_id"])["location"]["bracket_eligible"])

    def test_role_transfers_and_fortress_service_hold(self):
        p = _read("ATLAS_GEOGRAPHY_RECONCILIATION_V2.proposal.json")
        t = _read("ISLAND_CAUSEWAY_TOPOLOGY.founder_v2.json")
        es = {x["id"]: x for x in t["edges"]}
        for it in p["credential_policy"]["itineraries"]:
            self.assertFalse(it["travel_authorized"])
            for i, s in enumerate(it["steps"]):
                e = es[s["edge_id"]]
                self.assertIn(s["mode"], e["modes"])
                self.assertEqual({s["from"], s["to"]}, {e["from"], e["to"]})
                if i:
                    prev = it["steps"][i-1]
                    self.assertEqual(prev["to"], s["from"])
                    if prev["mode"] != s["mode"]:
                        self.assertTrue(any(q["node"] == s["from"] and q["from_mode"] == prev["mode"] and q["to_mode"] == s["mode"] for q in it["credential_transfers"]))
        s = p["fortress_service_resolution"]
        self.assertNotIn(s["id"], es)
        self.assertIsNone(s["live_route_id"])
        self.assertEqual(s["status"], "PROPOSED_NEW_LINK_NOT_IN_EXISTING_GRAPH")
        self.assertEqual(self.q("CONTENDER_FORTRESS")["location"]["atlas_reconciliation"]["service_resolution"], s)
        self.assertFalse(p["technology_policy"]["modern_diegetic_allowed"])
        self.assertFalse(p["technology_policy"]["mainland_export_allowed"])

    def test_last_field_supersession_preserves_source(self):
        p = _read("ATLAS_GEOGRAPHY_RECONCILIATION_V2.proposal.json")
        q = p["last_field_supersession"]
        self.assertEqual(q["old_candidate_snapshot"]["likely_physical_zone_ids"], ["REG-CENTRAL-BASIN"])
        self.assertEqual(q["proposed_candidate_revision"]["physical_zone_id"], "REG-INNER-SEA-LITTORAL")
        self.assertTrue(q["old_source_retained"])
        self.assertIsNone(q["proposed_candidate_revision"]["active_location_id"])
        self.assertEqual(self.q("LAST_FIELD")["location"]["access_status"], "HOLD_CHAMPIONSHIP_REVEAL_AND_ATLAS")
        self.assertEqual(self.q("LAST_FIELD_SUITES::PRESS_BALCONY")["location"]["access_status"], "HOLD_CHAMPIONSHIP_REVEAL_AND_ATLAS")

    def test_consumers_same_context(self):
        a = query("CHAMPIONS_WALK", 2026, consumer="MEMO", team_slot=1)
        b = query("CHAMPIONS_WALK", 2026, consumer="NOVEL", team_slot=1)
        self.assertEqual({k:v for k,v in a.items() if k != "consumer"}, {k:v for k,v in b.items() if k != "consumer"})

if __name__ == "__main__":
    unittest.main(verbosity=2)
