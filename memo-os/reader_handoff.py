"""Link the approved reader slots to the native compiler and the final PDF."""
import hashlib
import json
from pathlib import Path


def applies(week, season=2026):
    return type(week) is int and type(season) is int and (season, week) >= (2026, 13)


def reader_pages(manifest):
    pages = manifest.get("pages")
    count = manifest.get("expected_pages")
    if type(count) is not int or not 1 <= count <= 99 or not isinstance(pages, list):
        raise ValueError("READER_PLAN_REQUIRED")
    if any(not isinstance(p, dict) or type(p.get("slot")) is not int for p in pages):
        raise ValueError("INVALID_READER_SLOT")
    ordered = sorted(pages, key=lambda page: page["slot"])
    if [p["slot"] for p in ordered] != list(range(1, count + 1)):
        raise ValueError("READER_SLOTS_INCOMPLETE_OR_DUPLICATED")
    if any(p.get("role") not in ("COVER", "EDITORIAL", "SETUP", "ESCALATION", "RESULT") for p in pages):
        raise ValueError("UNKNOWN_READER_ROLE")
    if [p["slot"] for p in ordered if p.get("role") == "COVER"] != [1]:
        raise ValueError("SINGLE_OPENING_COVER_REQUIRED")
    return ordered


def selection(manifest):
    return [{"slot": p["slot"], "role": p.get("role"), "asset_path": p.get("asset_path"),
             "asset_sha256": p.get("asset_sha256"), "page_lock_receipt": p.get("page_lock_receipt")}
            for p in reader_pages(manifest)]


def check_assembly(manifest, root, pdf):
    """The issue manifest can gain review receipts after export; compare its selected rows."""
    root = root.resolve()
    path_value = manifest.get("assembly_receipt_path")
    if not isinstance(path_value, str) or not path_value or Path(path_value).is_absolute():
        raise ValueError("ASSEMBLY_RECEIPT_REQUIRED")
    path = (root / path_value).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError("ASSEMBLY_RECEIPT_INACCESSIBLE")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != manifest.get("assembly_receipt_sha256"):
        raise ValueError("ASSEMBLY_RECEIPT_HASH_MISMATCH")
    record = json.loads(raw)
    if (not isinstance(record, dict) or record.get("mode") != "candidate_export"
            or record.get("season") != manifest.get("season", 2026)
            or record.get("issue_id") != manifest.get("issue_id")
            or record.get("week") != manifest.get("week")
            or record.get("pdf_sha256") != hashlib.sha256(pdf.read_bytes()).hexdigest()
            or record.get("reader_selection") != selection(manifest)):
        raise ValueError("ASSEMBLY_RECEIPT_SCOPE_OR_SELECTION_MISMATCH")
    expected = record["reader_selection"]
    reported = record.get("pages")
    if (record.get("pdf_bytes") != pdf.stat().st_size or record.get("page_count") != len(expected)
            or not isinstance(reported, list) or len(reported) != len(expected)):
        raise ValueError("ASSEMBLY_RECEIPT_PAGE_COUNT_OR_SIZE")
    for page, row in zip(expected, reported):
        if (not isinstance(row, dict) or row.get("folio") != f"P{page['slot']:02d}"
                or row.get("sha256") != page["asset_sha256"] or row.get("dimensions") != [1080, 1920]
                or not isinstance(row.get("embedded_jpeg_sha256"), str)
                or len(row["embedded_jpeg_sha256"]) != 64):
            raise ValueError("ASSEMBLY_RECEIPT_PAGE_IDENTITY")
    return record
