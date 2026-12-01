import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
import compile_visual_render_inputs as c

class VisualRenderInputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result=c.compile_visual(c.ROOT)

    def test_integrated_inputs_match_repository(self):
        self.assertEqual(c.read(c.ROOT/c.OUTPUT),self.result)
        self.assertEqual(len(self.result["packets"]),34)
        self.assertTrue(all(not p["render_authorized"] and not p["provider_submission_allowed"] for p in self.result["packets"]))

    def test_cover_and_public_reveal_match(self):
        a,b=self.result["packets"][0],self.result["packets"][22]
        self.assertEqual(a["scene_context"],b["visual_commission"]["public_scene"])
        self.assertEqual(a["scene_context"]["landmarks"],["records desk","map wall"])
        self.assertFalse(a["scene_context"]["provider_environment_mount"])

    def test_ranking_portraits(self):
        p=self.result["packets"]
        refs=[x["id"] for n in (4,5) for x in p[n]["character_reference_candidates"]]
        self.assertEqual(len(refs),12)
        self.assertEqual(len(set(refs)),12)

    def test_unmatched_public_reveal_rejected(self):
        original=c.read
        def mutate(path):
            d=original(path)
            if path==c.ROOT/c.VIS:
                d["pages"][0]["location"]["landmarks"]=["invented tribunal"]
            return d
        with patch.object(c,"read",side_effect=mutate):
            with self.assertRaisesRegex(ValueError,"P01/P23 geography drift"):
                c.compile_visual(c.ROOT)

    def test_missing_portrait_rejected(self):
        original=c.read
        def mutate(path):
            d=original(path)
            if path==c.ROOT/c.VIS:
                d["pages"][4]["character_references"].pop()
            return d
        with patch.object(c,"read",side_effect=mutate):
            with self.assertRaisesRegex(ValueError,"rank portrait coverage"):
                c.compile_visual(c.ROOT)

    def test_wrong_result_branch_rejected(self):
        original=c.read
        def mutate(path):
            d=original(path)
            if path==c.ROOT/c.VIS:
                d["pages"][16]["selected_visual_branch"]="home"
            return d
        with patch.object(c,"read",side_effect=mutate):
            with self.assertRaisesRegex(ValueError,"conditional scene drift"):
                c.compile_visual(c.ROOT)

    def test_targeted_repairs_are_effective(self):
        p=self.result["packets"]
        self.assertIn("private business meeting",p[1]["exact_reader_copy"]["body"])
        self.assertIn("After three straight losses",p[31]["exact_reader_copy"]["body"])
        self.assertEqual(p[31]["special_direction"]["display_copy"],p[31]["exact_reader_copy"]["body"])
        self.assertEqual([x["id"] for x in p[0]["special_direction"]["auditions"]],list("ABCDE"))
        self.assertIn("case is closed",p[11]["composition"])
        self.assertEqual(p[21]["exact_reader_copy"]["historical_player_panel"]["points"],"17.20")
        self.assertIn("−13.5",p[21]["exact_reader_copy"]["private_ticket_label"])
        self.assertEqual(len(p[27]["exact_reader_copy"]["rows"]["completed_events"]),18)
        self.assertTrue(all(x["status"]=="complete" for x in p[27]["exact_reader_copy"]["rows"]["completed_events"]))

    def test_g02_founder_sequence_isolated(self):
        p=self.result["packets"]
        self.assertEqual(p[12]["exact_reader_copy"]["headline"],"The Bank Knows Its Own")
        self.assertNotIn("score_panel",p[12]["exact_reader_copy"])
        self.assertEqual([s["id"] for s in p[12]["selected_shots"]],["turn","wake","parcel"])
        self.assertEqual(p[13]["exact_reader_copy"]["headline"],"Special Delivery")
        self.assertIn("Losers Island",p[13]["exact_reader_copy"]["body"])
        self.assertEqual([s["id"] for s in p[13]["selected_shots"]],["open","ticket","lantern"])
        self.assertEqual(p[13]["exact_reader_copy"]["score_panel"]["away_points"],"168.75")
