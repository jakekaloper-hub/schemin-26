"""Week 13 desktop-to-reader regressions. All approvals here are synthetic fixtures."""
import json
import platform
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import compile_memo_pdf as compiler
from memo_png_intake import assemble, select, stage
from reader_handoff import check_assembly, reader_pages, selection


class ReaderHandoff(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.manifest = self.root / "issue-manifest.json"
        self.write({"season": 2026, "week": 13, "publication_state": "REVIEW", "expected_pages": 3,
                    "league_playoff_table_slots": [], "pages": [
                        {"slot": 3, "role": "EDITORIAL"}, {"slot": 1, "role": "COVER"},
                        {"slot": 2, "role": "EDITORIAL"}]})

    def read(self):
        return json.loads(self.manifest.read_text())

    def write(self, doc):
        self.manifest.write_text(json.dumps(doc))

    def candidate(self, slot, color, size=(1080, 1920)):
        source = self.root / "arbitrary-desktop-name.png"
        image = Image.new("RGB", size, color)
        ImageDraw.Draw(image).rectangle((40, 30, 165, 85), fill="white")
        image.save(source)
        return stage(self.manifest, slot, source)

    def review(self, slot, candidate, previous=None, role=None, visual=None):
        digest = candidate["asset_sha256"]
        shared = {"decision": "PASS", "page_sha256": digest, "reviewer_id": "fixture",
                  "reviewed_at": "2026-12-09T12:00:00Z", "review_method": "HUMAN_VISUAL_INSPECTION"}
        lock = {"page_state": "LOCKED", "week": 13, "folio": f"P{slot:02d}",
                "role": role or reader_pages(self.read())[slot - 1]["role"], "page_sha256": digest,
                "review_receipts": [
                    {**shared, "scope": "visual", "evidence_path": candidate["asset_path"],
                     "evidence_sha256": digest},
                    {**shared, "scope": "mobile", "checks": {"copy_legibility": "PASS"},
                     "evidence_path": candidate["mobile_proof_path"],
                     "evidence_sha256": candidate["mobile_proof_sha256"]}]}
        lock["review_receipts"][0].update(visual or {})
        name = f"lock-{slot}-{digest}.json"
        (self.root / name).write_text(json.dumps(lock))
        return select(self.manifest, slot, digest, name, previous)

    def select_three(self):
        for slot, color in enumerate(("red", "blue", "green"), 1):
            self.review(slot, self.candidate(slot, color))
        return reader_pages(self.read())

    def test_three_pages_replacement_reaches_reader_order_once(self):
        first = self.select_three()
        replacement = self.candidate(2, "purple")
        with self.assertRaisesRegex(ValueError, "SELECTION_CHANGED"):
            self.review(2, replacement)
        self.review(2, replacement, first[1]["asset_sha256"])
        self.assertFalse(self.review(2, replacement)["changed"])
        files = compiler.load_inputs(self.root, self.read(), 13, 3)
        self.assertEqual([f[1] for f in files],
                         [first[0]["asset_sha256"], replacement["asset_sha256"], first[2]["asset_sha256"]])
        self.assertTrue((self.root / first[1]["asset_path"]).is_file())

    def test_wrong_native_inputs_fail_before_selection(self):
        before = self.manifest.read_bytes()
        for dims in [(941, 1672), (916, 1717), (941, 1671), (1024, 1536)]:
            with self.subTest(dims=dims), self.assertRaisesRegex(ValueError, "WRONG_NATIVE_DIMENSIONS"):
                self.candidate(1, "blue", dims)
        self.assertEqual(self.manifest.read_bytes(), before)
        self.assertFalse((self.root / "candidates").exists())

    def test_cover_required_even_if_numbered_correctly(self):
        plan = self.read()
        plan["pages"][1]["role"] = "EDITORIAL"
        self.write(plan)
        with self.assertRaisesRegex(ValueError, "SINGLE_OPENING_COVER_REQUIRED"):
            self.candidate(1, "blue")

    def test_lock_from_an_interior_cannot_approve_cover(self):
        with self.assertRaisesRegex(ValueError, "PAGE_LOCK_ROLE_MISMATCH"):
            self.review(1, self.candidate(1, "red"), role="EDITORIAL")

    def test_duplicate_or_tampered_candidate_cannot_be_selected(self):
        self.review(1, self.candidate(1, "red"))
        with self.assertRaisesRegex(ValueError, "DUPLICATE_SOURCE_HASH"):
            self.review(2, self.candidate(2, "red"))
        newer = self.candidate(2, "purple")
        (self.root / newer["asset_path"]).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "STAGED_SOURCE_MISSING_OR_CHANGED"):
            self.review(2, newer)

    def test_changing_review_outside_page_lock_rejected(self):
        self.select_three()
        manifest = self.read()
        page = reader_pages(manifest)[1]
        page["review_receipts"][0]["reviewer_id"] = "another-reviewer"
        with self.assertRaisesRegex(ValueError, "PAGE_LOCK_REVIEW_CHANGED"):
            compiler.load_inputs(self.root, manifest, 13, 3)

    def test_revision_clears_stale_pdf_and_send_pointers(self):
        prior = self.select_three()
        plan = self.read()
        plan.update(pdf_path="earlier.pdf", assembly_receipt_path="earlier.receipt.json",
                    league_delivery={"status": "UNVERIFIED"})
        self.write(plan)
        self.review(2, self.candidate(2, "purple"), prior[1]["asset_sha256"])
        for field in ("pdf_path", "assembly_receipt_path", "league_delivery"):
            self.assertNotIn(field, self.read())

    def test_release_receipt_rechecks_order_and_actual_pdf(self):
        self.select_three()
        manifest = self.read()
        pdf = self.root / "example.pdf"
        pdf.write_bytes(b"fixture bytes")
        report = {"mode": "candidate_export", "season": 2026, "week": 13, "pdf_sha256": compiler.sha(pdf),
                  "reader_selection": selection(manifest), "pdf_bytes": pdf.stat().st_size, "page_count": 3,
                  "pages": [{"folio": f"P{p['slot']:02d}", "sha256": p["asset_sha256"], "dimensions": [1080, 1920],
                             "embedded_jpeg_sha256": "0" * 64} for p in reader_pages(manifest)]}
        receipt = self.root / "example.receipt.json"
        receipt.write_text(json.dumps(report))
        manifest.update(assembly_receipt_path=receipt.name, assembly_receipt_sha256=compiler.sha(receipt))
        check_assembly(manifest, self.root, pdf)
        alias = self.root / "alias"
        alias.symlink_to(self.root, target_is_directory=True)
        check_assembly(manifest, alias, pdf)
        with tempfile.TemporaryDirectory() as outside:
            external = Path(outside) / "receipt.json"
            external.write_bytes(receipt.read_bytes())
            link = self.root / "outside.json"
            link.symlink_to(external)
            with self.assertRaisesRegex(ValueError, "ASSEMBLY_RECEIPT_INACCESSIBLE"):
                check_assembly({**manifest, "assembly_receipt_path": link.name}, alias, pdf)
        manifest["pages"][0]["asset_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "SCOPE_OR_SELECTION_MISMATCH"):
            check_assembly(manifest, self.root, pdf)

    def representative_issue(self):
        plan = self.read()
        plan["league_id"] = "1417621"
        plan["league_playoff_table_slots"] = [3]
        pages = reader_pages(plan)
        ref = self.root / "boat.png"
        Image.new("RGB", (20, 20), "brown").save(ref)
        scene = {"slot": 2, "scene_id": "lake-rematch", "blocking": {"positions": "Stationary boat at dock"},
                 "character_intentions": [], "required_prop_ids": ["boat"],
                 "reference_receipts": [{"prop_id": "boat", "canonical_asset_path": ref.name,
                                         "expected_sha256": compiler.sha(ref)}]}
        direction = self.root / "scene.json"
        direction.write_text(json.dumps(scene))
        pages[1].update(role="SETUP", required_prop_ids=["boat"],
                        scene_direction_receipt={"path": direction.name, "sha256": compiler.sha(direction)})
        rows = [[f"Team {n}", str(100 if n < 8 else 0)] for n in range(1, 13)]
        capture = self.root / "ffhub.json"
        capture.write_text(json.dumps({"league_id": "1417621", "season": 2026, "through_week": 13,
                                      "runs": [{"name": "baseline", "tables": [[["Team Name", "Total"], *rows]]}]}))
        pages[2]["playoff_table"] = {"path": capture.name, "sha256": compiler.sha(capture),
                                    "through_week": 13, "run": "baseline"}
        self.write(plan)
        self.review(1, self.candidate(1, "red"))
        previous = None
        for color in ("blue", "purple"):
            candidate = self.candidate(2, color)
            visual = {"checks": {"staging": "PASS", "props": "PASS"},
                      "scene_direction_sha256": compiler.sha(direction), "review_method": "DELEGATED_VISUAL_INSPECTION",
                      "scene_proof_sha256": candidate["asset_sha256"], "reviewed_raster_path": candidate["asset_path"]}
            self.review(2, candidate, previous, visual=visual)
            previous = candidate["asset_sha256"]
        table = self.root / "table.png"
        image = Image.new("RGB", (1080, 1920), "green")
        draw = ImageDraw.Draw(image)
        for i, (team, odds) in enumerate(rows):
            draw.text((40, 40 + i * 100), f"{team}   {odds}%", fill="white", font_size=40)
        image.save(table)
        candidate = stage(self.manifest, 3, table)
        with self.assertRaisesRegex(ValueError, "expected 12 team rows"):
            self.review(3, candidate, visual={"visible_playoff_rows": rows[:-1]})
        self.review(3, candidate, visual={"visible_playoff_rows": rows})
        return [p["asset_sha256"] for p in reader_pages(self.read())]

    def test_representative_matchup_and_data_preflight(self):
        selected = self.representative_issue()
        files = compiler.load_inputs(self.root, self.read(), 13, 3)
        self.assertEqual([digest for _, digest, _ in files], selected)

    @unittest.skipUnless(platform.system() == "Darwin", "actual macOS export")
    def test_native_three_page_revision_and_artifact_gate(self):
        selected = self.representative_issue()
        pdf = self.root / "candidate.pdf"
        result = assemble(self.manifest, Path(pdf.name))
        self.assertEqual(result["status"], "ASSEMBLED_FOR_REVIEW")
        self.assertEqual(result, assemble(self.manifest, Path(pdf.name)))
        record = json.loads(pdf.with_suffix(".receipt.json").read_bytes())
        self.assertEqual(record["reader_selection"], selection(self.read()))
        self.assertEqual([p["sha256"] for p in record["pages"]], selected)
        self.assertEqual(record["release_authority"], "HOLD_REQUIRES_EXISTING_RELEASE_GATE")
        doc = self.read()
        receipt = pdf.with_suffix(".receipt.json")
        doc.update(assembly_receipt_path=receipt.name, assembly_receipt_sha256=compiler.sha(receipt))
        check_assembly(doc, self.root, pdf)
        from validate_artifacts import inspect
        self.assertEqual(inspect(doc, self.manifest), [])
