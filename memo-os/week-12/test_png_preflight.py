import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
import compile_png_preflight as c

ROOT = Path(__file__).resolve().parents[2]

class PNGPreflightTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = c.compile_packets(ROOT)

    def test_committed_packets_match(self):
        self.assertEqual(c.read(ROOT, c.CLOSURE / "png-preflight-packets.json"), self.result)
        self.assertEqual(len(self.result["packets"]), 34)
        self.assertTrue(all(not p["render_authorized"] and not p["provider_submission_allowed"] for p in self.result["packets"]))

    def test_selected_shot_variants(self):
        p = self.result["packets"]
        self.assertEqual(p[13]["selected_visual_branch"], "elimination")
        self.assertEqual(p[16]["selected_visual_branch"], "away")
        self.assertEqual(p[22]["selected_visual_branch"], "away")
        self.assertEqual(p[25]["selected_visual_branch"], "away")
        self.assertTrue(all(x["selected_shots"] for x in p[8:26]))

    def test_special_page_reference_candidates_are_not_provider_mounts(self):
        for n, ids in c.SPECIAL.items():
            refs = self.result["packets"][n-1]["character_reference_candidates"]
            self.assertEqual([r["id"] for r in refs], ids)
            self.assertTrue(all(not r["provider_mount"] for r in refs))

    def test_stale_receipt_rejected(self):
        original = c.read
        def mutate(root, path):
            value = original(root, path)
            if path == c.CLOSURE / "deterministic-audit.json":
                value["source_sha256"] = "0"*64
            return value
        with patch.object(c, "read", side_effect=mutate):
            with self.assertRaisesRegex(ValueError, "historical receipt unbound"):
                c.compile_packets(ROOT)

    def test_unreviewed_copy_or_extra_page_rejected(self):
        original = c.read
        for mode in ("copy", "extra"):
            def mutate(root, path):
                value = original(root, path)
                if path == c.CLOSURE / "complete-reader-copy.json":
                    if mode == "copy":
                        value["pages"][0]["body"] += " stale"
                    else:
                        value["pages"].append(dict(value["pages"][-1], page_id="W12-P35"))
                return value
            with self.subTest(mode=mode), patch.object(c, "read", side_effect=mutate):
                with self.assertRaises(ValueError):
                    c.compile_packets(ROOT)

    def test_third_pass_revision_bound(self):
        self.assertEqual(self.result["revision_reconciliation"]["third_pass_changed_folios"], c.IDS)
        self.assertTrue(self.result["revision_reconciliation"]["non_prose_contracts_unchanged"])
        original = c.read
        def mutate(root, path):
            value = original(root, path)
            if path == c.CLOSURE / "third-pass-verification.json":
                value["source_sha256"] = "0"*64
            return value
        with patch.object(c, "read", side_effect=mutate):
            with self.assertRaisesRegex(ValueError, "third-pass copy receipt stale"):
                c.compile_packets(ROOT)

    def test_latest_book_exact_display(self):
        p = self.result["packets"][32]["exact_reader_copy"]
        self.assertEqual(len(p["season_standings"]), 9)
        self.assertEqual(len(p["house_ledger"]), 8)
        self.assertTrue(any("−$24.51" in x for x in p["futures_lines"]))
        self.assertFalse(any("projected" in x.lower() or "pending" in x.lower() for x in p["futures_lines"]))

if __name__ == "__main__":
    unittest.main()
