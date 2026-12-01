"""Physical-file regressions with temporary synthetic images and fixture reviewers."""

import copy
from hashlib import sha256
import json
from pathlib import Path
import runpy
import tempfile
import unittest

from PIL import Image
from validate_native_inventory import BASE_IDS, ISSUE, REGISTER, inspect, release_errors

ROOT = Path(__file__).resolve().parents[2]


def write_json(path, obj):
    path.write_text(json.dumps(obj))
    return sha256(path.read_bytes()).hexdigest()


class NativeInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        cls.register = {"issue_id": ISSUE, "pages": []}
        cls.fixture = {"folios": []}
        for index, page in enumerate(BASE_IDS):
            cls.register["pages"].append({"page_id": page, "render_authorized": True})
            native = cls.root / f"{page}.png"
            phone = cls.root / f"{page}-390.png"
            im = Image.new("RGB", (1080, 1920), (index, 90, 102))
            im.save(native)
            im.resize((390, 693), Image.Resampling.BICUBIC).save(phone)
            digest = sha256(native.read_bytes()).hexdigest()
            receipt = cls.root / f"{page}-review.json"
            review_hash = write_json(receipt, {
                "page_id": page, "png_sha256": digest, "page_lock": "PASS", "reviewer_id": "fixture reviewer",
                "full_res_manual_pixel_review": True, "mobile_390px_manual_review": True,
                "mobile_file": phone.name, "mobile_sha256": sha256(phone.read_bytes()).hexdigest()})
            cls.fixture["folios"].append({
                "page_id": page, "render_authorized": True, "producer_id": "fixture producer",
                "native_file": native.name, "native_sha256": digest,
                "independent_native_inspection_receipt": receipt.name, "inspection_receipt_sha256": review_hash})
        (cls.root / REGISTER).parent.mkdir(parents=True)
        write_json(cls.root / REGISTER, cls.register)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_complete_cohort_in_promotion_entry(self):
        write_json(self.root / "test-inventory.json", self.fixture)
        self.assertEqual(release_errors(self.root, ["test-inventory.json"]), [])

    def test_active_manifest_validator_rejects_empty_evidence(self):
        validator = runpy.run_path(str(ROOT / "governance/publication-manifest/validate_publication_manifest.py"))
        doc = {"publications": [{"publication_id": ISSUE, "release_state": "RELEASED", "release_receipt_refs": []}]}
        self.assertTrue(any("Week 12 release requires" in error for error in validator["validate_manifest"](doc)))

    def test_empty_partial_and_reordered_inventories(self):
        for rows in [[], self.fixture["folios"][1:], self.fixture["folios"][::-1]]:
            with self.subTest(count=len(rows)):
                self.assertEqual(inspect(self.root, self.register, {"folios": rows})["state"], "HOLD")
        truncated = {"folios": self.fixture["folios"][:1]}
        self.assertEqual(inspect(self.root, {"issue_id": ISSUE, "pages": self.register["pages"][:1]}, truncated)["state"], "HOLD")

    def test_extra_folio_and_unrelated_mobile_rejected(self):
        register = copy.deepcopy(self.register)
        inventory = copy.deepcopy(self.fixture)
        register["pages"].append({"page_id": "W12-P35", "render_authorized": True})
        inventory["folios"].append(dict(inventory["folios"][0], page_id="W12-P35"))
        self.assertEqual(inspect(self.root, register, inventory)["state"], "HOLD")
        from validate_native_inventory import verify_page
        row = dict(self.fixture["folios"][0])
        receipt = json.loads((self.root / row["independent_native_inspection_receipt"]).read_text())
        other = self.root / f"{BASE_IDS[1]}-390.png"
        receipt.update(mobile_file=other.name, mobile_sha256=sha256(other.read_bytes()).hexdigest())
        ref = self.root / "unrelated-mobile.json"
        row.update(independent_native_inspection_receipt=ref.name,
                   inspection_receipt_sha256=write_json(ref, receipt))
        self.assertIn("not the deterministic derivative",
                      verify_page(self.root, row, self.register["pages"][0], set()))

    def test_individual_invalid_files_and_receipts(self):
        from validate_native_inventory import verify_page
        base = self.fixture["folios"][0]
        receipt = json.loads((self.root / base["independent_native_inspection_receipt"]).read_text())
        cases = [
            ({"native_file": receipt["mobile_file"]}, {}),
            ({"native_file": "absent.png"}, {}),
            ({"native_sha256": "0" * 64}, {}),
            ({"render_authorized": False}, {}),
            ({"producer_id": "fixture reviewer"}, {}),
            ({"inspection_receipt_sha256": "0" * 64}, {}),
            ({}, {"page_id": BASE_IDS[1]}),
            ({}, {"mobile_390px_manual_review": False}),
            ({}, {"page_lock": "PENDING"}),
            ({}, {"mobile_sha256": "0" * 64}),
        ]
        for edits, review_edits in cases:
            with self.subTest(edits=edits, review_edits=review_edits):
                row = copy.copy(base)
                if review_edits:
                    ref = self.root / "changed.json"
                    row["inspection_receipt_sha256"] = write_json(ref, dict(receipt, **review_edits))
                    row["independent_native_inspection_receipt"] = ref.name
                row.update(edits)
                self.assertIsNotNone(verify_page(self.root, row, self.register["pages"][0], set()))
        self.assertEqual(verify_page(self.root, base, self.register["pages"][0], {base["native_sha256"]}),
                         "duplicate native image")


if __name__ == "__main__":
    unittest.main()
