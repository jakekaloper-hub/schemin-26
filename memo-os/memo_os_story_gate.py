"""Fail-closed creative-story gate for new publication-candidate scene packets.

This supplements structural checks; it does not authorize a renderer or replace the Umpire.
Existing historical/legacy packets are unchanged unless publication_candidate=True.
"""
from __future__ import annotations

import hashlib
import json
import re

REQUIRED = (
    "verified_week_event", "source_receipt", "causal_action", "visible_consequence",
    "atlas_dependency", "character_relationship", "camera_decisive_instant",
    "non_reusable_league_detail", "independent_editorial_review",
)
REJECTED_GRAMMARS = {"static_ensemble_portrait", "generic_council_lineup", "decorative_character_rollcall"}


def validate_story_gate(packet: dict) -> list[str]:
    if packet.get("publication_candidate") is not True:
        return []
    story = packet.get("story_first")
    if not isinstance(story, dict):
        return ["publication candidate missing story_first evidence"]
    errors = []
    for key in REQUIRED:
        val = story.get(key)
        if not isinstance(val, str) or not val.strip():
            errors.append(f"missing story_first.{key}")
    if story.get("visual_grammar") in REJECTED_GRAMMARS:
        errors.append("rejected generic visual grammar")
    if story.get("most_principals_acting") is not True:
        errors.append("principals lack consequential action")
    if story.get("atlas_necessary") is not True:
        errors.append("atlas is a replaceable backdrop")
    if story.get("independent_editorial_verdict") != "PASS":
        errors.append("independent editorial acceptance missing")
    if story.get("source_fact_classification") not in {"VERIFIED_FACT", "COMMISSIONER_SUPPLIED_FACT"}:
        errors.append("no supported current-week fact anchor")
    return errors

def validate_manuscript_receipt(receipt: dict, manuscript: bytes, copy: bytes, producer: str, *, allow_empty_copy=False) -> list[str]:
    """Opt-in RC guard: exact bytes and structural review binding, not reviewer authentication."""
    if not isinstance(receipt, dict):
        return ["missing manuscript review receipt"]
    errors = []
    for name, payload in (("manuscript", manuscript), ("folio_copy", copy)):
        if not isinstance(payload, bytes) or (not payload.strip() and not (name == "folio_copy" and allow_empty_copy and payload == b"")):
            errors.append("missing " + name + " bytes")
        elif receipt.get(name + "_sha256") != hashlib.sha256(payload).hexdigest():
            errors.append(name + " hash mismatch")
    reviewer = receipt.get("reviewer")
    if not isinstance(producer, str) or not producer.strip() or not isinstance(reviewer, str) or not reviewer.strip() or reviewer.strip().casefold() == producer.strip().casefold():
        errors.append("distinct reviewer identity required")
    if receipt.get("verdict") != "PASS":
        errors.append("manuscript editorial acceptance missing")
    for key in ("specificity", "voice", "pacing", "fact_preservation"):
        if not isinstance(receipt.get(key), str) or not receipt[key].strip():
            errors.append("missing editorial rationale: " + key)
    return errors

# Deliberately narrow regression for a documented W6 reader-copy defect.
# A match is a line-edit flag, not an assessment of general literary quality.
def reader_copy_flags(copy: str) -> list[str]:
    if not isinstance(copy, str) or not copy.strip():
        return ["missing reader copy"]
    if re.search(r"\bno\s+mistaken\s+(?:two[- ]legged\s+)?mascot\s+pose\b", copy, re.I):
        return ["reader copy contains W6 artist-direction leakage"]
    return []


def validate_literary_intent_receipt(
    receipt: dict, expected_beats: dict, commissioned_copy: bytes,
    selected_png: bytes, producer: str, *, allow_empty_copy=False,
) -> list[str]:
    """Candidate-stage structural evidence guard; not visual QA or authenticated approval.

    expected_beats is the separately reviewed sequence contract, not self-selected
    from the raster. A visual equivalent is valid; an altered narrative beat
    needs a traceable decision. Never require verbatim prose on every folio.
    """
    if not isinstance(receipt, dict):
        return ["missing literary intent receipt"]
    errors = []
    if not isinstance(expected_beats, dict) or not expected_beats or any(
        not isinstance(k, str) or not k.strip() or not isinstance(v, str) or not v.strip()
        for k, v in expected_beats.items()
    ):
        return ["missing separately reviewed narrative beats"]
    intent_bytes = json.dumps(expected_beats, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    for name, payload in (("intent", intent_bytes), ("commissioned_copy", commissioned_copy), ("selected_png", selected_png)):
        if not isinstance(payload, bytes) or (not payload.strip() and not (name == "commissioned_copy" and allow_empty_copy and payload == b"")):
            errors.append("missing " + name + " bytes")
        elif receipt.get(name + "_sha256") != hashlib.sha256(payload).hexdigest():
            errors.append(name + " hash mismatch")
    if isinstance(selected_png, bytes) and not selected_png.startswith(b"\x89PNG\r\n\x1a\n"):
        errors.append("selected artifact lacks PNG signature")
    reviewer = receipt.get("reviewer")
    if not isinstance(producer, str) or not producer.strip() or not isinstance(reviewer, str) or not reviewer.strip() or reviewer.strip().casefold() == producer.strip().casefold():
        errors.append("distinct reviewer identity required")
    if receipt.get("verdict") != "PASS":
        errors.append("literary intent acceptance missing")
    rows = receipt.get("beats")
    if not isinstance(rows, dict) or set(rows) != set(expected_beats):
        errors.append("literary beat coverage mismatch")
        return errors
    for key, row in rows.items():
        if not isinstance(row, dict):
            errors.append("invalid beat review: " + key)
            continue
        state = row.get("disposition")
        if state not in ("PRESERVED", "VISUAL_EQUIVALENT", "AUTHORIZED_ADAPTATION"):
            errors.append("unresolved narrative beat: " + key)
        for field in ("source_evidence", "raster_evidence"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                errors.append("missing " + field + ": " + key)
        if state == "AUTHORIZED_ADAPTATION" and (
            not isinstance(row.get("decision_ref"), str) or not row["decision_ref"].strip()
        ):
            errors.append("missing adaptation decision: " + key)
    return errors


def requires_editorial_intent(packet: dict) -> bool:
    week = packet.get("production_week")
    if (type(week) is int and week >= 13) or packet.get("editorial_intent_required") is True:
        return True
    # Native Week 13 previsualization packets use candidate_id, not production_week.
    for key in ("candidate_id", "page_id"):
        value = packet.get(key)
        if isinstance(value, str):
            match = re.match(r"^W([0-9]+)-", value)
            if match and int(match.group(1)) >= 13:
                return True
    return False


def validate_editorial_stage(packet: dict, selected_png: bytes | None = None) -> list[str]:
    """Apply pre-render review and post-render intent proof for new W13+ packets.

    This is an additive structural gate. It never authenticates review claims,
    chooses a literary winner, or authorizes rendering by itself. No paths from
    untrusted packet data are opened; caller supplies actual selected PNG bytes.
    """
    if not requires_editorial_intent(packet):
        return []
    editorial = packet.get("editorial_intent")
    if not isinstance(editorial, dict):
        return ["missing editorial_intent evidence"]
    manuscript = editorial.get("manuscript")
    copy = editorial.get("commissioned_copy")
    if not isinstance(manuscript, str) or not manuscript.strip():
        return ["missing manuscript text"]
    # The exact W13 scoreboard is a deterministic data-only folio, never a fake narrative.
    # The render entrypoint verifies its canonical commission before using this exception.
    data_only = (packet.get("page_id") == "W13-P03" and packet.get("page_content_mode") == "DETERMINISTIC_ONLY" and editorial.get("content_mode") == "DETERMINISTIC_ONLY" and copy == "" and isinstance(packet.get("deterministic_data_fields"), dict) and isinstance(packet["deterministic_data_fields"].get("module_data"), list) and len(packet["deterministic_data_fields"]["module_data"]) == 6)
    if not isinstance(copy, str) or (not copy.strip() and not data_only):
        return ["missing commissioned reader copy"]
    producer = editorial.get("producer")
    expected = editorial.get("expected_beats")
    if not isinstance(expected, dict) or not expected or any(
        not isinstance(k, str) or not k.strip() or not isinstance(v, str) or not v.strip()
        for k, v in expected.items()
    ):
        return ["missing separately reviewed narrative beats"]
    intent = json.dumps(expected, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    receipt = editorial.get("manuscript_review")
    errors = ([] if data_only else reader_copy_flags(copy)) + validate_manuscript_receipt(
        receipt, manuscript.encode("utf-8"), copy.encode("utf-8"), producer, allow_empty_copy=data_only
    )
    if not isinstance(receipt, dict) or receipt.get("intent_sha256") != hashlib.sha256(intent).hexdigest():
        errors.append("pre-render narrative intent hash mismatch")
    # Detect stage spoofing via either established status or supplied PNG bytes.
    post_render = packet.get("status") in ("RENDERED", "PAGE_LOCKED") or selected_png is not None
    if post_render:
        errors.extend(validate_literary_intent_receipt(
            editorial.get("raster_review"), expected, copy.encode("utf-8"), selected_png, producer, allow_empty_copy=data_only
        ))
    return errors


def prepare_candidate_review(row: dict, source_bytes: bytes) -> dict:
    """Bind proposed copy to actual source bytes; never grant approval."""
    meta = row.get("reader_copy_candidate")
    identifier = row.get("candidate_id") or row.get("id")
    if not isinstance(meta, dict) or not isinstance(identifier, str):
        return {"state":"HOLD","errors":["missing candidate source binding"]}
    errors = []
    blob = hashlib.sha1(b"blob " + str(len(source_bytes)).encode() + b"\0" + source_bytes).hexdigest()
    if meta.get("source_blob") != blob:
        errors.append("candidate source blob mismatch")
    if meta.get("source_section") != identifier:
        errors.append("candidate source section mismatch")
    lines = source_bytes.decode("utf-8").splitlines()
    heading = re.compile(r"^(?:#### |\*\*)" + re.escape(identifier) + r" — ")
    matches = [i for i,line in enumerate(lines) if heading.match(line)]
    if len(matches) != 1:
        return {"state":"HOLD","errors":errors+["candidate source heading missing or ambiguous"]}
    selected = []
    for line in lines[matches[0]+1:]:
        if re.match(r"^(?:#|\*\*W13-|\*\*Deterministic facts|\*\*Protected choices|\*Production note)",line):
            break
        selected.append(line)
    body = "\n".join(selected).strip()
    if identifier == "SUP-SCOREBOARD" and body == "No narrative body; use only the actual verified six-result matrix and existing headline.":
        body = ""
    feature = isinstance(row.get("copy_budget"),dict)
    budget = row["copy_budget"].get("max_words") if feature else row.get("copy_budget")
    packet_body = row["copy_budget"].get("proposed_excerpt") if feature else meta.get("body")
    if packet_body != body:
        errors.append("candidate body differs from source section")
    if meta.get("word_count") != len(body.split()) or type(budget) is not int or len(body.split()) > budget:
        errors.append("candidate word count or budget mismatch")
    if body:
        errors.extend(reader_copy_flags(body))
    elif identifier != "SUP-SCOREBOARD":
        errors.append("missing candidate reader body")
    beats = meta.get("expected_beats")
    if not isinstance(beats,dict) or not beats or any(not isinstance(k,str) or not k.strip() or not isinstance(v,str) or not v.strip() for k,v in beats.items()):
        errors.append("missing proposed narrative beats")
    if meta.get("manuscript_review") is not None or meta.get("raster_review") is not None:
        errors.append("candidate contains review claims; use approved receipt workflow")
    if errors:
        return {"state":"HOLD","errors":errors}
    intent = json.dumps(beats,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()
    return {"state":"READY_FOR_EDITORIAL_REVIEW","candidate_id":identifier,
            "source_blob":blob,"source_sha256":hashlib.sha256(source_bytes).hexdigest(),
            "body_sha256":hashlib.sha256(body.encode()).hexdigest(),
            "intent_sha256":hashlib.sha256(intent).hexdigest(),"word_count":len(body.split()),
            "manuscript_review":None,"raster_review":None,"can_render":False}
