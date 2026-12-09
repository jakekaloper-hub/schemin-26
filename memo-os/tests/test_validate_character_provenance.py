import copy, hashlib, tempfile, unittest
from pathlib import Path
from validate_character_provenance import validate_character_provenance, validate_selected_page, validate_scene_brief


def sha(b): return hashlib.sha256(b).hexdigest()


class RenderProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.root=Path(self.t.name)
        (self.root/"source.jpeg").write_bytes(b"synthetic source")
        (self.root/"raster.png").write_bytes(b"synthetic page master")
        self.receipt={
            "character_id":"CHAR-TEST-OWNER","owner_id":"OWNER-TEST",
            "canonical_asset_path":"source.jpeg",
            "expected_sha256":sha(b"synthetic source"),
            "mounted_sha256":sha(b"synthetic source"),
            "generation_reference_id":"native-ref-1",
            "subject_slot":"subject-1",
            "subject_binding_id":"binding-receipt-1",
            "subject_binding_proven":True,
            "renderer_route":"test-renderer",
            "mount_receipt_id":"test-mount",
            "capability_receipt_id":"test-capability",
            "output_instance_id":"test-output",
            "generation_operator_id":"artist",
            "independent_reviewer_id":"auditor",
            "reviewed_raster_path":"raster.png",
            "raster_sha256":sha(b"synthetic page master"),
            "raster_qa_decision":"PASS"}
        self.d={"publication_state":"PUBLISHED","pages":[{"slot":1,"characters":["CHAR-TEST-OWNER"],
                "asset_sha256":sha(b"synthetic page master"),
                "character_generation_receipts":[self.receipt]}]}

    def fails(self,data,needle):
        errs=validate_character_provenance(data,self.root)
        self.assertTrue(any(needle in e for e in errs),errs)

    def test_synthetic_contract_shape_passes_not_identity_proof(self):
        self.assertEqual(validate_character_provenance(self.d,self.root),[])

    def test_no_subject_binding(self):
        d=copy.deepcopy(self.d);d["pages"][0]["character_generation_receipts"][0]["subject_binding_proven"]=False
        self.fails(d,"unproven reference-to-subject")

    def test_missing_mount(self):
        d=copy.deepcopy(self.d);d["pages"][0]["character_generation_receipts"][0]["mount_receipt_id"]=""
        self.fails(d,"missing mount_receipt_id")

    def test_wrong_mounted_source(self):
        d=copy.deepcopy(self.d);d["pages"][0]["character_generation_receipts"][0]["mounted_sha256"]="0"*64
        self.fails(d,"mounted source hash mismatch")

    def test_missing_source_bytes(self):
        d=copy.deepcopy(self.d);d["pages"][0]["character_generation_receipts"][0]["canonical_asset_path"]="absent.jpeg"
        self.fails(d,"missing accessible canonical_asset_path")

    def test_swap_subject(self):
        d=copy.deepcopy(self.d);d["pages"][0]["character_generation_receipts"][0]["character_id"]="CHAR-WRONG"
        self.fails(d,"unexpected or duplicated")

    def test_missing_second_character_receipt(self):
        d=copy.deepcopy(self.d);d["pages"][0]["characters"].append("CHAR-SECOND")
        self.fails(d,"missing generation receipts")

    def test_reviewer_is_creator(self):
        d=copy.deepcopy(self.d);d["pages"][0]["character_generation_receipts"][0]["independent_reviewer_id"]="artist"
        self.fails(d,"not independent")

    def test_missing_generation_operator_cannot_prove_independence(self):
        for value in (None, "", "   "):
            with self.subTest(value=value):
                d=copy.deepcopy(self.d)
                receipt=d["pages"][0]["character_generation_receipts"][0]
                if value is None:
                    receipt.pop("generation_operator_id")
                else:
                    receipt["generation_operator_id"]=value
                self.fails(d,"missing generation_operator_id")

    def test_raster_qa_failed(self):
        d=copy.deepcopy(self.d);d["pages"][0]["character_generation_receipts"][0]["raster_qa_decision"]="HOLD"
        self.fails(d,"failed final-raster")

    def test_raster_swapped(self):
        d=copy.deepcopy(self.d);d["pages"][0]["asset_sha256"]="a"*64
        self.fails(d,"final-raster hash mismatch")

    def test_review_not_proven_by_field(self):
        d=copy.deepcopy(self.d);d["pages"][0]["character_generation_receipts"]=[]
        self.fails(d,"missing generation receipts")

    def test_review_candidate_not_published(self):
        d=copy.deepcopy(self.d);d["publication_state"]="REVIEW"
        d["pages"][0]["character_generation_receipts"]=[]
        self.assertEqual(validate_character_provenance(d,self.root),[])




class SelectedPageReviewTests(unittest.TestCase):
    def setUp(self):
        from PIL import Image

        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.image = Image.new("RGB", (1080, 1920), "darkgreen")
        self.image.paste("orange", (0, 100, 400, 900))
        self.image.save(self.base / "selected.png")
        self.image.resize((390, 693), Image.Resampling.LANCZOS).save(self.base / "phone.png")
        self.image.crop((0, 0, 540, 960)).save(self.base / "shot.png")
        self.image.crop((0, 100, 200, 300)).save(self.base / "boat.png")
        self.image.crop((0, 800, 200, 1000)).save(self.base / "dog.png")
        self.page = {
            "slot": 23, "role": "SETUP", "asset_path": "selected.png",
            "asset_sha256": self.digest("selected.png"), "characters": ["dog"],
            "character_generation_receipts": [{
                "character_id": "dog", "owner_id": "owner", "canonical_asset_path": "dog.png",
                "expected_sha256": self.digest("dog.png"), "mounted_sha256": self.digest("dog.png"),
                "generation_reference_id": "reference", "subject_slot": "dog", "subject_binding_id": "binding",
                "subject_binding_proven": True, "renderer_route": "fixture", "mount_receipt_id": "mount",
                "capability_receipt_id": "capability", "output_instance_id": "output",
                "generation_operator_id": "artist", "independent_reviewer_id": "reader",
                "reviewed_raster_path": "selected.png", "raster_sha256": self.digest("selected.png"),
                "raster_qa_decision": "PASS",
            }]
        }
        self.packet = {
            "slot": 23, "scene_id": "lake-dawn", "blocking": {"positions": "Dog at helm, boat stationary."},
            "character_intentions": [{"character_id": "dog"}], "required_prop_ids": ["boat"],
            "reference_receipts": [
                {"prop_id": "boat", "canonical_asset_path": "boat.png", "expected_sha256": self.digest("boat.png")},
                {"character_id": "dog", "canonical_asset_path": "dog.png", "expected_sha256": self.digest("dog.png")},
            ],
            "scene_proof_sha256": self.digest("shot.png"),
        }
        self.mobile = self.review("mobile", "phone.png", ["copy_legibility"])
        self.visual = self.review("visual", "shot.png", ["staging", "identity", "props"])
        self.visual["reviewed_raster_path"] = "selected.png"
        self.page["review_receipts"] = [self.mobile, self.visual]
        self.bind_packet()

    def digest(self, name):
        return sha((self.base / name).read_bytes())

    def bind_packet(self):
        import json
        (self.base / "scene.json").write_text(json.dumps(self.packet))
        self.page["scene_direction_receipt"] = {"path": "scene.json", "sha256": self.digest("scene.json")}
        self.visual["scene_direction_sha256"] = self.digest("scene.json")

    def review(self, scope, image, checks):
        return {
            "scope": scope, "decision": "PASS", "reviewer_id": "reader",
            "reviewed_at": "2026-12-09", "review_method": "HUMAN_VISUAL_INSPECTION",
            "page_sha256": self.page["asset_sha256"], "evidence_path": image,
            "evidence_sha256": self.digest(image), "checks": dict.fromkeys(checks, "PASS"),
        }

    def assert_error(self, substring):
        errors = validate_selected_page(self.page, self.base)
        self.assertTrue(any(substring in e for e in errors), errors)

    def test_real_bound_phone_and_scene_images_pass(self):
        self.assertEqual(validate_selected_page(self.page, self.base), [])

    def test_stale_character_revision_blocks_selection_and_assembly(self):
        import json
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from memo_png_intake import select, stage
        from compile_memo_pdf import load_inputs

        self.page.update(slot=1, role="COVER")
        self.packet["slot"] = 1
        self.bind_packet()
        self.page["character_generation_receipts"][0]["raster_sha256"] = self.digest("shot.png")
        manifest = {"week": 13, "season": 2026, "expected_pages": 1, "publication_state": "REVIEW",
                    "league_playoff_table_slots": [], "pages": [self.page]}
        path = self.base / "manifest.json"
        path.write_text(json.dumps(manifest))
        staged = stage(path, 1, self.base / "selected.png")
        lock = {"page_state": "LOCKED", "week": 13, "folio": "P01", "role": "COVER",
                "page_sha256": staged["asset_sha256"], "review_receipts": self.page["review_receipts"]}
        (self.base / "lock.json").write_text(json.dumps(lock))
        with self.assertRaisesRegex(ValueError, "final-raster hash mismatch"):
            select(path, 1, staged["asset_sha256"], "lock.json", self.page["asset_sha256"])
        self.page["page_lock_receipt"] = {"path": "lock.json", "sha256": self.digest("lock.json")}
        with self.assertRaisesRegex(ValueError, "final-raster hash mismatch"):
            load_inputs(self.base, manifest, 13, 1)

    def test_brief_before_any_generation_or_review(self):
        self.packet.pop("scene_proof_sha256")
        self.bind_packet()
        brief = {key: self.page[key] for key in ("slot", "role", "characters", "scene_direction_receipt")}
        for name in ("selected.png", "phone.png", "shot.png"):
            (self.base / name).unlink()
        self.assertEqual(validate_scene_brief(brief, self.base), [])
        (self.base / "boat.png").write_bytes(b"wrong boat source")
        self.assertTrue(any("bytes mismatch" in e for e in validate_scene_brief(brief, self.base)))

    def test_brief_rejects_omission_or_bad_blocking_before_render(self):
        self.page["required_prop_ids"] = ["boat", "skis"]
        self.assertTrue(any("prop list" in e for e in validate_scene_brief(self.page, self.base)))
        self.packet["blocking"]["positions"] = " "
        self.bind_packet()
        self.assertTrue(any("blocking" in e for e in validate_scene_brief(self.page, self.base)))

    def test_future_scene_proof_does_not_require_rewriting_approved_brief(self):
        self.packet.pop("scene_proof_sha256")
        self.bind_packet()
        self.assertEqual(validate_scene_brief(self.page, self.base), [])
        self.assertEqual(validate_selected_page(self.page, self.base), [])

    def test_delegated_reviewer_must_check_real_proof(self):
        self.mobile["review_method"] = self.visual["review_method"] = "DELEGATED_VISUAL_INSPECTION"
        self.assertEqual(validate_selected_page(self.page, self.base), [])
        self.mobile["reviewer_id"] = "artist"
        self.assert_error("mobile reviewer not independent")
        self.mobile["reviewer_id"] = "umpire"
        self.mobile["checks"].clear()
        self.assert_error("copy_legibility")

    def test_scene_only_review_does_not_cover_final_raster(self):
        self.visual["reviewed_raster_path"] = "shot.png"
        self.assert_error("reviewed_raster_path")

    def test_wrong_native_geometry_fails(self):
        self.page["asset_path"] = "phone.png"
        self.page["asset_sha256"] = self.mobile["page_sha256"] = self.digest("phone.png")
        self.assert_error("1080×1920")

    def test_rehashed_unrelated_proof_fails_pixel_comparison(self):
        from PIL import Image
        Image.new("RGB", (390, 693), "purple").save(self.base / "phone.png")
        self.mobile["evidence_sha256"] = self.digest("phone.png")
        self.assert_error("mobile proof pixels")

    def test_master_as_phone_proof_fails(self):
        self.mobile.update(evidence_path="selected.png", evidence_sha256=self.digest("selected.png"))
        self.assert_error("390px RGB PNG")

    def test_character_source_or_boat_omission_fails(self):
        self.packet["reference_receipts"].pop(0)
        self.bind_packet()
        self.assert_error("missing scene character or prop reference")
        self.packet["reference_receipts"].append({"prop_id": "boat", "canonical_asset_path": "boat.png",
                                                  "expected_sha256": self.digest("boat.png")})
        self.bind_packet()
        self.page["character_generation_receipts"][0]["mounted_sha256"] = "0" * 64
        self.assert_error("mounted character source")

    def test_another_slot_or_scene_revision_fails(self):
        self.packet["slot"] = 24
        self.bind_packet()
        self.assert_error("another page")
        self.packet["slot"] = 23
        self.bind_packet()
        self.visual["scene_direction_sha256"] = "0" * 64
        self.assert_error("different scene direction")

    def test_different_reviewed_shot_fails(self):
        self.visual.update(evidence_path="dog.png", evidence_sha256=self.digest("dog.png"))
        self.assert_error("commissioned scene proof")

    def test_reviewer_identity_or_staging_absent_fails(self):
        self.visual["reviewer_id"] = "artist"
        self.assert_error("reviewer not independent")
        self.visual["reviewer_id"] = "umpire"
        self.visual["checks"].pop("staging")
        self.assert_error("must pass staging")

    def test_planned_not_required_and_forward_review_fails_closed(self):
        self.mobile["checks"] = {}
        case = {"publication_state": "PLANNED", "season": 2026, "week": 13, "pages": [self.page]}
        self.assertEqual(validate_character_provenance(case, self.base), [])
        case["publication_state"] = "REVIEW"
        self.assertTrue(any("copy_legibility" in e for e in validate_character_provenance(case, self.base)))
        case["week"] = 12
        self.assertEqual(validate_character_provenance(case, self.base), [])
        case.update(season=2027, week=1)
        self.assertTrue(any("copy_legibility" in e for e in validate_character_provenance(case, self.base)))


if __name__=="__main__":unittest.main()
