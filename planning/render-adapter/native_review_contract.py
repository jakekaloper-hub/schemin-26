"""Review-only native compatibility checks. Never grants render or release authority.

Uses existing Week 13 reference-transport assignments. Operator-observed evidence
is deliberately distinct from provider-origin attachment and subject-binding receipts.
"""
from __future__ import annotations

import hashlib
import re

HEX = re.compile(r"[0-9a-f]{64}\Z")
DK = "CHAR-WILSON-LOOK"
STALE_DK = "d6279c5ca904c20de1e5800490d1fed42aa24c8674d051654b29838291459a10"


def check_native_review(slot: dict, reference_bytes: dict, observations: dict | None = None) -> dict:
    """Validate actual locally supplied bytes and explicitly scoped operator evidence.

    A positive review verdict is only evidence for the compatibility review; it
    does not permit calling a renderer, promoting sources, or locking a page.
    """
    errors = []
    subjects = slot.get("subjects")
    if not isinstance(subjects, list) or not subjects:
        errors.append("CHARACTER_SUBJECTS_REQUIRED")
        subjects = []
    if any(not isinstance(s, dict) for s in subjects):
        errors.append("INVALID_SUBJECT")
        subjects = []
    ids = [s.get("character_id") for s in subjects]
    subject_slots = [s.get("subject_slot") for s in subjects]
    if (any(not isinstance(c, str) or not c.startswith("CHAR-") for c in ids)
            or len(set(ids)) != len(ids) or any(not isinstance(s, str) or not s for s in subject_slots)
            or len(set(subject_slots)) != len(subject_slots)):
        errors.append("INVALID_OR_DUPLICATE_SUBJECT_MAP")
    if not isinstance(reference_bytes, dict) or set(reference_bytes) != set(ids):
        errors.append("EXACT_REFERENCE_SET_REQUIRED")
        reference_bytes = {}
    checked = []
    for s in subjects:
        cid = s.get("character_id")
        data = reference_bytes.get(cid)
        expected = s.get("approved_presentation_sha256")
        if not isinstance(data, bytes) or not data.startswith(b"\x89PNG\r\n\x1a\n"):
            errors.append(f"REFERENCE_BYTES_MISSING_OR_INVALID:{cid}")
            continue
        actual = hashlib.sha256(data).hexdigest()
        if cid == DK and actual == STALE_DK:
            errors.append("STALE_DK_REFERENCE")
        if not isinstance(expected, str) or not HEX.fullmatch(expected) or actual != expected:
            errors.append(f"PRESENTATION_HASH_MISMATCH:{cid}")
            continue
        checked.append({"character_id": cid, "subject_slot": s["subject_slot"], "sha256": actual})
    # Never convert a local reference check into a provider receipt. Observations
    # are kept separate, and absent evidence remains unknown.
    observed = observations if isinstance(observations, dict) else {}
    if observed.get("origin") != "OPERATOR_OBSERVED_NATIVE_CONTEXT":
        errors.append("NATIVE_CONTEXT_OBSERVATION_MISSING")
    if observed.get("asset_id") != slot.get("asset_id") or not slot.get("asset_id"):
        errors.append("ASSET_OBSERVATION_MISMATCH")
    if observed.get("subjects") != checked:
        errors.append("OBSERVED_REFERENCE_MAP_MISMATCH")
    if not isinstance(observed.get("observation_id"), str) or not observed.get("observation_id", "").strip():
        errors.append("OBSERVATION_ID_REQUIRED")
    # Even a complete operator observation is not authenticated provider evidence.
    return {
        "state": "REVIEW_EVIDENCE_COMPLETE_ONLY" if not errors else "REVIEW_EVIDENCE_HOLD",
        "errors": errors,
        "local_verified_subjects": checked,
        "provider_mount_state": "UNPROVEN",
        "provider_subject_binding_state": "UNPROVEN",
        "primary_source_promotion": False,
        "generation_eligible": False,
        "publication_eligible": False,
        "page_lock": False,
    }
