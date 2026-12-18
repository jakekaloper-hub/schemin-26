"""Scoped source selection cannot bypass the active primary or runtime gates."""
import base64
import copy
import hashlib
import unittest
from canon.characters.runtime.generation_eligibility import issue_eligibility
from canon.characters.runtime.reference_authority import (
    SCOPED_REFERENCE_RECORDS,
    W15_2_SCOPED_SOURCE_SELECTION,
    POSTSEASON_SCOPE_KEY,
    validate_scoped_supplemental_reference,
    validate_reference_candidate,
    request_authority_state,
)

# 1x1 valid PNG fixture, not actual character art.
PNG_B64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jgZkAAAAASUVORK5CYII="
PNG = base64.b64decode(PNG_B64)
CID = "CHAR-WILSON-LOOK"
PITTS = "CHAR-PHILLIP-PITTS"
OLD_DK_SHA = "d6279c5ca904c20de1e5800490d1fed42aa24c8674d051654b29838291459a10"
OLD_PITTS_SHA = "31b9d7be295ba662b1332897ef7c33e2f64e92aeefb2d6abe625c08bac914c0c"


def fixture_record(cid, hist_sha, suffix):
    sha = hashlib.sha256(PNG).hexdigest()
    blob = hashlib.sha1(f"blob {len(PNG)}\0".encode() + PNG).hexdigest()
    return {
        "character_id": cid,
        "reference_id": f"PLAYOFF_APPEARANCE:{cid}:{suffix}",
        "classification": "COMMISSIONER_APPROVED_SCOPED_POSTSEASON_APPEARANCE_REFERENCE",
        "selection_state": "APPROVED_SCOPED_REFERENCE_SOURCE",
        "approved_scopes": [W15_2_SCOPED_SOURCE_SELECTION],
        "scope_key": POSTSEASON_SCOPE_KEY,
        "approval_state": "APPROVED",
        "approval_date": "2026-12-18",
        "approval_evidence": "Explicit Commissioner-approved scoped appearance",
        "source_kind": "GENERATED",
        "repository_path": f"canon/characters/assets/{cid}/approved/{suffix}.png",
        "sha256": sha,
        "git_blob_sha": blob,
        "bytes": len(PNG),
        "dimensions": {"width": 1, "height": 1},
        "mime_type": "image/png",
        "historical_primary_identity_sha256": hist_sha,
        "primary_identity_supersession": False,
        "reference_lineage": [{"sha256": "a"*64}],
        "actual_mount": None,
    }


def candidate_from(record):
    candidate = {key: record[key] for key in (
        "character_id", "reference_id", "sha256", "git_blob_sha", "repository_path",
        "source_kind", "bytes", "dimensions", "mime_type"
    )}
    candidate["filename"] = record["repository_path"].rsplit("/", 1)[-1]
    return candidate


class ScopedSupplementalReferenceTests(unittest.TestCase):

    def setUp(self):
        self.registry = {"entries": [
            {"character_id": CID, "approval_state": "APPROVED", "expected_sha256": OLD_DK_SHA},
            {"character_id": PITTS, "approval_state": "APPROVED", "expected_sha256": OLD_PITTS_SHA},
        ]}
        self.record = fixture_record(CID, OLD_DK_SHA, "W15.2-P009-HARNESS-V2")
        self.pitts = fixture_record(PITTS, OLD_PITTS_SHA, "W15.2-LOOK-BOOK-V1")
        self.authority = {
            SCOPED_REFERENCE_RECORDS: [self.record, self.pitts],
            "master_lineup": {"creative_claw_asset_id": "master", "name": "master.png"},
            "source_visual_conflicts": [{
                "character_id": CID,
                "state": "ACTIVE_CANON_VISUAL_CONFLICT_HOLD",
                "affected_expected_sha256": OLD_DK_SHA
            }]
        }
        self.candidate = candidate_from(self.record)

    def assert_blocked(self, result, reason):
        self.assertEqual(result["state"], "SCOPED_REFERENCE_SOURCE_BLOCKED")
        self.assertEqual(result["reason"], reason)
        self.assertFalse(result["generation_eligible"])
        self.assertFalse(result["renderer_attachment_proven"])
        self.assertFalse(result["subject_binding_proven"])
        self.assertFalse(result["C1_visual_QA_passed"])

    def validate(self, candidate=None, payload=PNG_B64,
                 scope=W15_2_SCOPED_SOURCE_SELECTION, cid=CID):
        return validate_scoped_supplemental_reference(
            cid, self.candidate if candidate is None else candidate,
            payload, scope=scope, source_registry=self.registry,
            authority_registry=self.authority
        )

    def test_owner_approved_scoped_source_selects_both_subjects(self):
        for cid, record in [(CID, self.record), (PITTS, self.pitts)]:
            result = self.validate(candidate_from(record), cid=cid)
            self.assertEqual(result["state"], "SCOPED_REFERENCE_SOURCE_SELECTED")
            self.assertEqual(result["source_integrity"]["sha256"], record["sha256"])
            self.assertEqual(result["historical_primary_identity_sha256"],
                             record["historical_primary_identity_sha256"])
            self.assertFalse(result["primary_identity_supersession"])
            for key in ("generation_eligible", "renderer_attachment_proven",
                        "subject_binding_proven", "C1_visual_QA_passed", "release_eligible"):
                self.assertFalse(result[key])

    def test_source_selection_receipt_cannot_issue_generation_token(self):
        result = self.validate()
        receipt = issue_eligibility(
            "test", [CID], [], "test", {"state": "CAPABILITY_VERIFIED"},
            authority_receipt=result, signing_key="test-only-signer",
        )
        self.assertEqual(receipt["state"], "GENERATION_BLOCKED")
        self.assertEqual(receipt["reason"], "CURRENT_SOURCE_AUTHORITY_REQUIRED")
        self.assertNotIn("token", receipt)

    def test_unknown_retroactive_and_folio_scopes_block(self):
        for scope in (None, "W15_1", "W15_2_FOLIO", POSTSEASON_SCOPE_KEY, ""):
            self.assert_blocked(self.validate(scope=scope), "SCOPED_REFERENCE_SCOPE_UNAUTHORIZED")

    def test_wrong_character_scope_and_duplicate_active_records_block(self):
        self.assert_blocked(self.validate(cid=PITTS), "SCOPED_REFERENCE_CANDIDATE_MISMATCH")
        self.record["scope_key"] = "W15_1"
        self.assert_blocked(self.validate(), "SCOPED_REFERENCE_APPROVAL_UNRESOLVED")
        self.record["scope_key"] = POSTSEASON_SCOPE_KEY
        self.authority[SCOPED_REFERENCE_RECORDS].append(copy.deepcopy(self.record))
        self.assert_blocked(self.validate(), "SCOPED_REFERENCE_APPROVAL_UNRESOLVED")

    def test_mismatched_candidate_fields_block(self):
        for key, value in (
            ("character_id", PITTS), ("reference_id", "old"),
            ("sha256", OLD_DK_SHA), ("git_blob_sha", "0"*40),
            ("filename", "wrong.png"), ("source_kind", "PRIMARY"),
            ("repository_path", "outside.png"), ("bytes", len(PNG)+1),
            ("dimensions", {"width": 2, "height": 1}),
            ("mime_type", "image/jpeg"),
        ):
            candidate = dict(self.candidate, **{key: value})
            self.assert_blocked(self.validate(candidate), "SCOPED_REFERENCE_CANDIDATE_MISMATCH")

    def test_absent_or_corrupt_actual_bytes_block(self):
        for payload in (None, "", "   "):
            self.assert_blocked(self.validate(payload=payload), "SCOPED_REFERENCE_EXACT_BYTES_REQUIRED")
        for payload in ("INVALID!", base64.b64encode(b"not png").decode()):
            self.assert_blocked(self.validate(payload=payload), "SCOPED_REFERENCE_BINARY_PROOF_FAILED")

    def test_declared_approval_lineage_or_historical_authority_cannot_be_removed(self):
        fields = [
            ("primary_identity_supersession", True),
            ("historical_primary_identity_sha256", "0"*64),
            ("approval_state", "PENDING"),
            ("approval_evidence", ""),
            ("reference_lineage", []),
        ]
        for key, value in fields:
            original = self.record[key]
            self.record[key] = value
            self.assert_blocked(self.validate(), "SCOPED_REFERENCE_APPROVAL_EVIDENCE_INVALID")
            self.record[key] = original

    def test_wrong_binary_integrity_even_matching_candidate_metadata_blocks(self):
        self.record["git_blob_sha"] = "a"*40
        self.assert_blocked(self.validate(candidate_from(self.record)), "SCOPED_REFERENCE_BINARY_PROOF_FAILED")
        self.record["git_blob_sha"] = self.candidate["git_blob_sha"]
        self.record["bytes"] += 1
        self.assert_blocked(self.validate(candidate_from(self.record)), "SCOPED_REFERENCE_BYTE_SIZE_MISMATCH")

    def test_unscoped_generated_and_stale_DK_primary_still_block(self):
        self.assertEqual(
            validate_reference_candidate(CID, self.candidate, self.registry, self.authority)["reason"],
            "DERIVED_REFERENCE_CANNOT_SEED_PRODUCTION")
        self.assertEqual(
            validate_reference_candidate(CID, {"sha256": OLD_DK_SHA, "source_kind": "PRIMARY",
                "asset_id": "historical-dk"}, self.registry, self.authority)["reason"],
            "ACTIVE_VISUAL_CANON_CONFLICT")
        self.assertEqual(
            request_authority_state([CID], {CID: self.candidate}, self.registry, self.authority)["state"],
            "GENERATION_BLOCKED")

    def test_approved_reference_cannot_be_relabeled_as_historical_primary(self):
        self.record["sha256"] = OLD_DK_SHA
        self.assert_blocked(self.validate(candidate_from(self.record)),
                            "SCOPED_REFERENCE_APPROVAL_EVIDENCE_INVALID")

    def test_traversal_approved_path_not_accepted(self):
        self.record["repository_path"] = f"canon/characters/assets/{CID}/approved/../other.png"
        self.assert_blocked(self.validate(candidate_from(self.record)),
                            "SCOPED_REFERENCE_APPROVED_FIELDS_INVALID")


if __name__ == "__main__":
    unittest.main()
