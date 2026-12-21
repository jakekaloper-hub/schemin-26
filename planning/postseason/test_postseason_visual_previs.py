import unittest
from pathlib import Path
import sys
from copy import deepcopy
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from compile_postseason_visual_previs import load_previs, compile_folio, verify_source_pins
class VisualPrevisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m, cls.r = load_previs()
    def hydrate(self, folio):
        return compile_folio(folio, manifest=self.m, references=self.r)
    def test_complete_issue_previs(self):
        self.assertEqual([i["week"] for i in self.m["issues"]], [15,16,17])
        self.assertEqual([len(i["pages"]) for i in self.m["issues"]], [18,14,12])
        self.assertEqual([len(i["round_fixture_slots"]) for i in self.m["issues"]], [3,2,1])
        for i in self.m["issues"]:
            self.assertIsNone(i["official_entrants"])
            self.assertIsNone(i["cover_lock"])
            self.assertEqual(i["pages"][0]["role"], "COVER")
            for j,p in enumerate(i["pages"]):
                self.assertEqual(p["folio_id"], f'W{i["week"]}-P{j+1:02d}')
                self.assertEqual(p["previous"], i["pages"][j-1]["folio_id"] if j else None)
                self.assertEqual(p["next"], i["pages"][j+1]["folio_id"] if j+1<len(i["pages"]) else None)
                self.assertEqual(sum(p["art_text_ratio"].values()),100)
                self.assertTrue(all(p["composition"].values()))
                self.assertTrue(p["image_tells"] and p["prose_tells"] and p["mobile_risk"])
                self.assertFalse(p["deterministic_data_layer"]["generated_text_allowed"])
    def test_all_folios_hydrate(self):
        pages = [p for i in self.m["issues"] for p in i["pages"]]
        self.assertEqual(len(pages), 44)
        for p in pages:
            h = self.hydrate(p["folio_id"])
            self.assertFalse(h["render_eligible"])
            self.assertFalse(h["publication_eligible"])
            self.assertFalse(h["world_writeback"])
            self.assertIsNone(h["candidate_location_context"]["location"]["active_location_id"])
    def test_reference_coverage(self):
        self.assertEqual(len(self.r["arena_boards"]),6)
        self.assertEqual(sum(len(b["camera_boards"]) for b in self.r["arena_boards"]),30)
        self.assertEqual(sum(len(b["history_bindings"]) for b in self.r["arena_boards"]),56)
        self.assertEqual(len(self.r["support_boards"]),17)
        self.assertEqual(len(self.r["subordinate_boards"]),3)
        self.assertEqual(len(self.r["heritage_boards"]),9)
        for b in self.r["arena_boards"]:
            self.assertTrue(all(s["reference_bytes"] is None and not s["render_eligible"] for s in b["camera_boards"]))
    def test_three_personal_stages_for_every_fixture_slot(self):
        for i in self.m["issues"]:
            for v in i["round_fixture_slots"]:
                self.assertIsNone(v["selected_obstacle_id"])
                self.assertIsNone(v["winner"])
                stages=[p for p in i["pages"] if p.get("phase") and p["location_handle"]==v["venue_id"]]
                self.assertEqual([p["phase"] for p in stages],["opening","counterpressure","decisive"])
                for p in stages:
                    self.assertEqual([x["role"] for x in p["principal_action_slots"]],["A","B"])
                    self.assertTrue(all(x["personally_performs_required"] and x["character_id"] is None for x in p["principal_action_slots"]))
                    self.assertIsNone(p["official_result"])
                    self.assertIsNotNone(p["stage_position_template"])
                self.assertEqual(stages[-1]["result_reveal"],"CERTIFIED_ESPN_ONLY")
    def test_source_drift_fails_closed(self):
        m=deepcopy(self.m);m["source_pins"][0]["git_blob_sha"]="0"*40
        with self.assertRaises(ValueError):
            verify_source_pins(m)
    def test_injected_result_rejected(self):
        m=deepcopy(self.m);p=m["issues"][0]["pages"][0];p["official_result"]={"winner":"FAKE"}
        with self.assertRaises(ValueError):
            compile_folio(p["folio_id"],manifest=m,references=self.r)
    def test_wrong_early_final_reveal_rejected(self):
        m=deepcopy(self.m);p=m["issues"][0]["pages"][0]
        p["location_handle"]="CAND-POST-LAST-FIELD";p["environment_reference_id"]="POST-ENV-LF"
        with self.assertRaises(ValueError):
            compile_folio(p["folio_id"],manifest=m,references=self.r)
    def test_reference_release_rejected(self):
        r=deepcopy(self.r);b=next(b for b in r["support_boards"] if b["node_id"]=="CAUSEWAY_RIDGE");b["render_eligible"]=True
        with self.assertRaises(ValueError):
            compile_folio("W15-P01",manifest=self.m,references=r)
    def test_unknown_folio_rejected(self):
        with self.assertRaises(ValueError):
            self.hydrate("W18-P99")
    def test_technology_and_source_locks(self):
        g=self.m["global_gates"]
        self.assertFalse(g["qualification_locked"])
        for k in ("draws_selected","official_fixtures","certified_results","actual_art_renders","approved_reference_assets"):
            self.assertEqual(g[k],0)
        self.assertFalse(self.r["source_boundaries"]["modern_diegetic"])
        self.assertFalse(self.r["source_boundaries"]["championship_public_reveal"])
        self.assertEqual(len(self.m["advisory_lenses"]["production"]),12)
        self.assertEqual(len(self.m["advisory_lenses"]["inklings"]),8)
    def test_mismatched_board_rejected(self):
        m=deepcopy(self.m);p=m["issues"][0]["pages"][0];p["environment_reference_id"]="POST-ENV-TAILGATE_COMMONS"
        with self.assertRaises(ValueError):
            compile_folio(p["folio_id"],manifest=m,references=self.r)
    def test_actual_memo_adapter(self):
        from memo_adapter import compile_memo_postseason_folio
        for i in self.m["issues"]:
            p=i["pages"][0]
            self.assertEqual(compile_memo_postseason_folio(p["folio_id"]),self.hydrate(p["folio_id"]))

    def test_empty_concept_generation_is_not_page_release(self):
        from compile_postseason_visual_previs import compile_empty_environment_batch, compile_empty_environment_candidate
        batch = compile_empty_environment_batch()
        self.assertEqual(len(batch), 35)
        self.assertEqual(len({x["reference_id"] for x in batch}), 35)
        for p in batch:
            self.assertTrue(p["candidate_generation_permitted"])
            self.assertFalse(p["render_eligible"])
            self.assertFalse(p["publication_eligible"])
            self.assertFalse(p["world_writeback"])
            self.assertTrue(p["private_internal_review_only"])
            self.assertEqual(p["participants"], [])
            self.assertIsNone(p["winner"])
            self.assertIsNone(p["actual_asset"])
        quarry = compile_empty_environment_candidate("POST-ENV-IQ")
        self.assertEqual(quarry["shot_id"], "IQ-ESTABLISH-01")
        self.assertIn("limestone", quarry["prompt"].lower())
        self.assertIn("No participants", quarry["prompt"])
        final = compile_empty_environment_candidate("POST-ENV-LF")
        self.assertTrue(final["private_internal_review_only"])
        self.assertFalse(final["publication_eligible"])

    def test_empty_concept_unknown_reference_rejected(self):
        from compile_postseason_visual_previs import compile_empty_environment_candidate
        with self.assertRaises(ValueError):
            compile_empty_environment_candidate("UNREGISTERED")
        with self.assertRaises(ValueError):
            compile_empty_environment_candidate("POST-ENV-IQ", shot_id="FAKE")

if __name__=="__main__":
    unittest.main(verbosity=2)
