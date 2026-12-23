#!/usr/bin/env python3
"""Read-only auxiliary Week 15 playoff native PNG and visible-copy gate.

A pass of this utility attests only geometry/format/string checks; it can never
establish native generation provenance, Canon subject binding, diegetic staging,
text margins, visual legibility, branch truth, authorizations, or final release.
"""
import argparse
from collections import Counter
import hashlib
import io
import json
import re
import struct
import unicodedata
import zlib
from pathlib import Path

from PIL import Image

REQUIRED = (1080, 1920)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
FRACTIONAL_WEEK = re.compile(
    r"\bweek\s*15\s*[.\-_/,:·–—]\s*\d+\b|\bw15\s*[.\-_/,:·–—]\s*\d+\b|(?<![\w.])15\s*[.]\s*[12](?![\d.])",
    re.IGNORECASE,
)
INTERNAL_ID = re.compile(r"\bP\s*0\d{2}(?:\s*[-–—]\s*W\d+)?\b", re.IGNORECASE)
PAGE_NUMBER = re.compile(
    r"\b(?:page|folio|sheet|slot)\s*(?:no\.?\s*)?[#:]?\s*\d+\b"
    r"|\b(?:[1-9]\d?)\s+(?:of)\s+(?:3[0-8]|\d{1,2})\b",
    re.IGNORECASE,
)
BARE_NUMBER = re.compile(r"^[\s\-–—·|#]*(?:\d{1,3})(?:\s*/\s*\d{1,3})?[\s\-–—·|#]*$")


def raw_native_report(path):
    raw = Path(path).read_bytes()
    h = hashlib.sha256(raw).hexdigest()
    git = hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
    result = {
        "file": str(path), "bytes": len(raw), "sha256": h,
        "git_blob_sha": git, "expected": list(REQUIRED), "errors": [],
        "scope": "format_and_raw_geometry_only_not_native_origin_or_final_acceptance",
    }
    errors = result["errors"]
    if len(raw) < 33 or raw[:8] != PNG_SIGNATURE:
        errors.append("INVALID_PNG_SIGNATURE_OR_TRUNCATED_IHDR")
    else:
        chunk_length, typ = struct.unpack(">I4s", raw[8:16])
        if chunk_length != 13 or typ != b"IHDR":
            errors.append("FIRST_CHUNK_NOT_VALID_IHDR")
        else:
            result["ihdr_dimensions"] = list(struct.unpack(">II", raw[16:24]))
            received_crc = struct.unpack(">I", raw[29:33])[0]
            if zlib.crc32(raw[12:29]) & 0xffffffff != received_crc:
                errors.append("IHDR_CRC_MISMATCH")
            if tuple(result["ihdr_dimensions"]) != REQUIRED:
                errors.append("NATIVE_IHDR_DIMENSIONS_WRONG")
    try:
        with Image.open(io.BytesIO(raw)) as im:
            result.update(format=im.format, mode=im.mode, decoded_dimensions=list(im.size), frames=getattr(im, "n_frames", 1))
            if im.format != "PNG":
                errors.append("DECODE_NOT_PNG")
            if im.mode not in {"RGB", "RGBA"}:
                errors.append("UNEXPECTED_MODE_REQUIRES_MANUAL_POLICY_REVIEW")
            if im.size != REQUIRED:
                errors.append("NATIVE_DECODE_DIMENSIONS_WRONG")
            if result["frames"] != 1:
                errors.append("NOT_SINGLE_STATIC_FRAME")
            im.verify()
        with Image.open(io.BytesIO(raw)) as im:
            im.load()
    except (OSError, ValueError, SyntaxError) as exc:
        errors.append(f"PNG_VERIFICATION_OR_FULL_DECODE_FAILED:{type(exc).__name__}")
    if "ihdr_dimensions" in result and "decoded_dimensions" in result:
        if result["ihdr_dimensions"] != result["decoded_dimensions"]:
            errors.append("IHDR_DECODE_DISAGREE")
    result["checks_passed"] = not errors
    return result


def visible_copy_report(strings):
    if not isinstance(strings, list) or not all(isinstance(s, str) for s in strings):
        raise ValueError("visible copy must be a list of strings, never internal metadata")
    violations = []
    for index, original in enumerate(strings):
        norm = unicodedata.normalize("NFKC", original)
        for pattern, kind in (
            (FRACTIONAL_WEEK, "FRACTIONAL_WEEK_FORBIDDEN"),
            (INTERNAL_ID, "VISIBLE_INTERNAL_ID_FORBIDDEN"),
            (PAGE_NUMBER, "VISIBLE_PAGE_NUMBER_FORBIDDEN"),
        ):
            if pattern.search(norm):
                violations.append({"index": index, "text": original, "reason": kind})
        if BARE_NUMBER.fullmatch(norm):
            violations.append({"index": index, "text": original, "reason": "BARE_NUMERIC_FURNITURE_REVIEW"})
    return {
        "strings": len(strings), "checks_passed": not violations,
        "violations": violations, "scope": "string_hygiene_only_not_OCR_or_visual_review",
    }



def overlay_report(data, source):
    """Verify exact treatment coverage and inspect whitelisted strings only."""
    items = data["treatments"]
    expected = [item["treatment_id"] for item in source["folios"]]
    actual = [item["treatment_id"] for item in items]
    expected_by_id = {item["treatment_id"]: item for item in source["folios"]}
    errors, violations = [], []
    if Counter(actual) != Counter(expected) or len(actual) != 38 or len(set(actual)) != 38:
        errors.append("TREATMENT_COVERAGE_OR_UNIQUENESS_MISMATCH")
    if set(item["reader_slot_internal_only"] for item in items) != set(range(1, 33)):
        errors.append("READER_SLOT_SET_NOT_1_THROUGH_32")
    for item in items:
        tid = item["treatment_id"]
        check = visible_copy_report(item["allowed_ordered_visible_strings_static"])
        violations.extend({"treatment_id": tid, **v} for v in check["violations"])
        declared_slots = [slot.get("text") for slot in item["exact_copy_slots_ordered"]
                          if isinstance(slot.get("text"), str)]
        if declared_slots != item["allowed_ordered_visible_strings_static"]:
            errors.append(f"{tid}_ORDERED_STATIC_WHITELIST_MISMATCH")
        if item["native_geometry"] != {"width_px": 1080, "height_px": 1920, "aspect_ratio": "9:16"}:
            errors.append(f"{tid}_CANDIDATE_GEOMETRY_BAD")
        if item["qa"]["render_authorized"] is not False or item["qa"]["release_eligible"] is not False:
            errors.append(f"{tid}_PRESENTATION_OVERLAY_UNAUTHORIZED_PROMOTION")
        if item["branch_guard"]["actual_outcome"] is not None or item["branch_guard"]["release_eligible"] is not False:
            errors.append(f"{tid}_OUTCOME_OR_RELEASE_PROMOTION")
        baseline = expected_by_id.get(tid)
        if baseline is not None and item["source_exact_copy_unchanged_provenance"] != baseline["proposed_exact_copy"]:
            errors.append(f"{tid}_SOURCE_COPY_PROVENANCE_CHANGED")
        if baseline is not None and item["reader_slot_internal_only"] != baseline["reader_slot"]:
            errors.append(f"{tid}_ORIGINAL_READER_SLOT_CHANGED")
    return {
        "source_treatments": len(expected), "candidate_treatments": len(actual),
        "candidate_reader_slots": len(set(item["reader_slot_internal_only"] for item in items)),
        "visible_strings": sum(len(item["allowed_ordered_visible_strings_static"]) for item in items),
        "errors": errors, "violations": violations, "checks_passed": not errors and not violations,
        "scope": "candidate_coverage_and_visible_copy_only_not_recompile_or_final_acceptance",
    }

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--png", type=Path)
    parser.add_argument("--visible-copy", type=Path,
                        help="JSON list of exact audience-visible strings or object.visible_strings")
    parser.add_argument("--audience-overlay", type=Path, help="All 38 manuscript candidate treatments")
    parser.add_argument("--source-contracts", type=Path, help="Historical compiled source contracts")
    args = parser.parse_args(argv)
    if args.png is None and args.visible_copy is None and args.audience_overlay is None:
        parser.error("provide --png, --visible-copy and/or --audience-overlay")
    if (args.audience_overlay is None) != (args.source_contracts is None):
        parser.error("--audience-overlay and --source-contracts must be used together")
    reports = {}
    if args.png is not None:
        reports["png"] = raw_native_report(args.png)
    if args.visible_copy is not None:
        data = json.loads(args.visible_copy.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            data = data.get("visible_strings", data.get("allowed_ordered_visible_strings_static"))
        reports["visible_copy"] = visible_copy_report(data)
    if args.audience_overlay is not None:
        data = json.loads(args.audience_overlay.read_text(encoding="utf-8"))
        source = json.loads(args.source_contracts.read_text(encoding="utf-8"))
        reports["audience_overlay"] = overlay_report(data, source)
    print(json.dumps(reports, indent=2, ensure_ascii=False))
    return 0 if all(report["checks_passed"] for report in reports.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
