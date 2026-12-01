"""Structural negative cases for the non-authorizing lettering rehearsal."""
import copy
import json
import unittest
from pathlib import Path
from rehearse_png_lettering import ROOT, PACKETS, exact_groups, render

class LetteringTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packets={x["page_id"]:x for x in json.loads((ROOT/PACKETS).read_text())["packets"]}

    def test_cover_historical_score_distinct_from_current(self):
        text=" ".join(exact_groups(self.packets["W12-P01"])["body"])
        for v in ("223.14","135.14","177.32","138.87","Fictional caption: HOUSE VICTORY"):
            self.assertIn(v,text)

    def test_book_complete_exact_text(self):
        x=self.packets["W12-P33"]["exact_reader_copy"]
        y=exact_groups(self.packets["W12-P33"])
        self.assertEqual(y["left"],[s for g in x["weekly_groups"] for s in [g["heading"],*g["lines"]]])
        self.assertEqual(sum(len(g["lines"]) for g in x["weekly_groups"]),13)
        self.assertEqual(len(x["season_standings"]),9)
        self.assertEqual(len(x["house_ledger"]),8)
        self.assertIn("Official Book overall −$24.51.",y["footer"])
        self.assertEqual(y["footer"],[x["futures_heading"],*x["futures_lines"]])

    def test_authorized_state_cannot_be_used_as_rehearsal(self):
        p=copy.deepcopy(self.packets["W12-P01"])
        p["render_authorized"]=True
        with self.assertRaisesRegex(ValueError,"unexpected approval state"):
            render(p,Path("/no-font"),Path("/no-font"))

    def test_unapproved_extra_page_cannot_be_rendered(self):
        p=copy.deepcopy(self.packets["W12-P01"])
        p["page_id"]="W12-P35"
        with self.assertRaisesRegex(ValueError,"unsupported rehearsal page"):
            render(p,Path("/no-font"),Path("/no-font"))
