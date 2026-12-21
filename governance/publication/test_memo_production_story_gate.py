"""Week-neutral render entrypoint regression tests for future Memo issues."""
import unittest
from unittest.mock import patch
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2] / 'memo-os'))
import scene_direction
from week4_render_eligibility import render_eligibility

class MemoProductionStoryGateTests(unittest.TestCase):
    def test_future_week_missing_scene_rejected(self):
        for week in (5, 7, 8, 12, 14, 202):
            with self.subTest(week=week):
                out = render_eligibility({"production_week": week})
                self.assertEqual(out["reason"], "STORY_FIRST_SCENE_MISSING")
    def test_future_week_false_candidate_flag_cannot_bypass(self):
        out = render_eligibility({"production_week": 9, "publication_candidate": False})
        self.assertEqual(out["reason"], "STORY_FIRST_SCENE_MISSING")
    def test_explicit_publication_requires_scene_without_week(self):
        out = render_eligibility({"publication_candidate": True})
        self.assertEqual(out["reason"], "STORY_FIRST_SCENE_MISSING")
    def test_week_four_legacy_flow_not_newly_blocked_by_story_gate(self):
        out = render_eligibility({"production_week": 4})
        self.assertNotEqual(out["reason"], "STORY_FIRST_SCENE_MISSING")


    def test_w13_entry_rejects_missing_editorial_after_scene(self):
        with patch.object(scene_direction, "preflight", return_value={"status":"PREVIS_READY"}):
            out = render_eligibility({"production_week":13,"scene_direction":{},"editorial_intent_required":False})
        self.assertEqual(out["reason"],"EDITORIAL_INTENT_NOT_READY")

    def test_legacy_week_still_uses_existing_entry(self):
        with patch.object(scene_direction, "preflight", return_value={"status":"PREVIS_READY"}):
            out = render_eligibility({"production_week":12,"scene_direction":{}})
        self.assertEqual(out["reason"],"PAGE_PACKET_INVALID")

    def test_native_w13_candidate_id_cannot_bypass_scene(self):
        out = render_eligibility({"candidate_id":"W13-G-01","render_eligible":False})
        self.assertEqual(out["reason"],"STORY_FIRST_SCENE_MISSING")

    def test_w13_cannot_fall_through_to_week4_authority(self):
        import week4_render_eligibility as entry
        keys = ["page_id","page_number","page_function","narrative_purpose","story_beat","fact_dependencies","character_ids","character_authority_refs","exact_reference_assets","world_state_ref","venue_ref","geography_ref","composition","foreground","midground","background","text_hierarchy","headline","copy_fields","deterministic_data_fields","visual_objects","negative_constraints","drift_risks","rejection_conditions","mobile_readability_requirements","previous_page","next_page","status","story_authority_id","story_authority_hash","story_authority_receipt","story_authority_state","story_page_role","visual_job","prose_job","data_job","transition_job"]
        p={k:None for k in keys}
        p.update({"production_week":13,"scene_direction":{},"page_id":"W13-P01","status":"PAGE_RENDER_ELIGIBLE"})
        with patch.object(scene_direction,"preflight",return_value={"status":"PREVIS_READY"}), patch("memo_os_story_gate.validate_editorial_stage",return_value=[]), patch.object(entry,"story_authority_matrix",side_effect=AssertionError("legacy authority must not be used")):
            self.assertEqual(entry.render_eligibility(p)["reason"],"CURRENT_ISSUE_AUTHORITY_UNRESOLVED")

if __name__ == "__main__":
    unittest.main()
