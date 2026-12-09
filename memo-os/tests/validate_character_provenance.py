"""Character provenance gate for Memo release candidates after Week 5 drift.

This is a RECEIPT validator, not a likeness classifier or renderer attestation.
It fails closed when source-asset-to-subject-to-final-raster evidence is absent.
"""
from pathlib import Path
import hashlib
import json
import re

HEX64 = re.compile(r"^[0-9a-f]{64}$")
HEX40 = re.compile(r"^[0-9a-f]{40}$")


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _bound_file(base, record, path_key, hash_key):
    """Resolve an evidence file under the edition directory and check its actual bytes."""
    if not isinstance(record, dict):
        raise ValueError(f"missing {path_key}")
    name = record.get(path_key)
    if not isinstance(name, str) or not name.strip() or Path(name).is_absolute():
        raise ValueError(f"invalid {path_key}")
    path = (base / name).resolve()
    if not path.is_relative_to(base) or not path.is_file() or _sha(path) != record.get(hash_key):
        raise ValueError(f"{path_key} missing or bytes mismatch")
    return path


def _visual_inspection(page, scope, required_checks):
    reviews = page.get("review_receipts")
    if not isinstance(reviews, list):
        raise ValueError(f"missing {scope} review")
    matching = [r for r in reviews if isinstance(r, dict) and r.get("scope") == scope]
    if len(matching) != 1:
        raise ValueError(f"one {scope} review required")
    review = matching[0]
    methods = {"HUMAN_VISUAL_INSPECTION", "DELEGATED_VISUAL_INSPECTION"}
    if (review.get("decision") != "PASS" or review.get("review_method") not in methods
            or review.get("page_sha256") != page.get("asset_sha256")):
        raise ValueError(f"{scope} visual inspection absent or stale")
    for key in ("reviewer_id", "reviewed_at"):
        if not isinstance(review.get(key), str) or not review[key].strip():
            raise ValueError(f"{scope} review missing {key}")
    operators = {r.get("generation_operator_id") for r in page.get("character_generation_receipts", [])
                 if isinstance(r, dict)}
    operators.add(page.get("generation_operator_id"))
    if review["reviewer_id"] in operators:
        raise ValueError(f"{scope} reviewer not independent of generation")
    checks = review.get("checks")
    if not isinstance(checks, dict) or any(checks.get(key) != "PASS" for key in required_checks):
        raise ValueError(f"{scope} review must pass {', '.join(required_checks)}")
    return review


def _verify_phone_review(page, base):
    from PIL import Image
    master = _bound_file(base, page, "asset_path", "asset_sha256")
    review = _visual_inspection(page, "mobile", ["copy_legibility"])
    proof = _bound_file(base, review, "evidence_path", "evidence_sha256")
    with Image.open(master) as original, Image.open(proof) as submitted:
        if original.format != "PNG" or original.size != (1080, 1920):
            raise ValueError("selected master must be a native 1080×1920 PNG")
        size = (390, round(original.height * 390 / original.width))
        if submitted.format != "PNG" or submitted.mode != "RGB" or submitted.size != size:
            raise ValueError("mobile evidence must be the 390px RGB PNG proof")
        expected = original.convert("RGB").resize(size, Image.Resampling.LANCZOS)
        if expected.tobytes() != submitted.tobytes():
            raise ValueError("mobile proof pixels differ from the selected raster")


def _scene_brief(page, base):
    declaration = page.get("scene_direction_receipt")
    source = _bound_file(base, declaration, "path", "sha256")
    packet = json.loads(source.read_bytes())
    if (not isinstance(packet, dict) or not isinstance(packet.get("scene_id"), str)
            or not packet["scene_id"].strip() or not isinstance(packet.get("blocking"), dict)
            or not isinstance(packet["blocking"].get("positions"), str)
            or not packet["blocking"]["positions"].strip()):
        raise ValueError("scene direction missing scene ID or blocking")
    if type(page.get("slot")) is not int or type(packet.get("slot")) is not int or packet["slot"] != page["slot"] or page["slot"] < 1:
        raise ValueError("scene direction belongs to another page")
    characters = set(page.get("characters") or [])
    intentions = packet.get("character_intentions")
    if (not isinstance(intentions, list) or not all(isinstance(i, dict) for i in intentions)
            or {i.get("character_id") for i in intentions} != characters):
        raise ValueError("scene direction character list differs from selected page")
    references = packet.get("reference_receipts")
    props = packet.get("required_prop_ids")
    if (not isinstance(references, list) or not isinstance(props, list)
            or not all(isinstance(p, str) and p.strip() for p in props)):
        raise ValueError("scene references and required prop IDs must be listed")
    if len(set(props)) != len(props):
        raise ValueError("duplicate required prop IDs")
    if "required_prop_ids" in page and set(props) != set(page["required_prop_ids"]):
        raise ValueError("scene direction prop list differs from selected page")
    bound_characters, bound_props = {}, set()
    for reference in references:
        _bound_file(base, reference, "canonical_asset_path", "expected_sha256")
        character = reference.get("character_id")
        prop = reference.get("prop_id")
        if character and not prop and character in characters and character not in bound_characters:
            bound_characters[character] = reference["expected_sha256"]
        elif prop and not character and prop in props and prop not in bound_props:
            bound_props.add(prop)
        else:
            raise ValueError("unexpected or duplicate scene reference")
    if set(bound_characters) != characters or bound_props != set(props):
        raise ValueError("missing scene character or prop reference")
    return packet, bound_characters, bound_props


def _has_scene(page):
    return bool(page.get("characters") or page.get("required_prop_ids") or "scene_direction_receipt" in page
                or page.get("role") in {"SETUP", "ESCALATION", "RESULT"})


def validate_scene_brief(page, base):
    """Check the page-specific scene direction and physical references before generation."""
    if not _has_scene(page):
        return []
    try:
        _scene_brief(page, Path(base).resolve())
    except (OSError, ValueError, TypeError) as exc:
        return [f"page {page.get('slot')}: {exc}"]
    return []


def _verify_scene_review(page, base):
    from PIL import Image
    packet, characters, props = _scene_brief(page, base)
    receipts = page.get("character_generation_receipts") or []
    mounted = {r.get("character_id"): r.get("mounted_sha256") for r in receipts if isinstance(r, dict)}
    if any(mounted.get(character) != digest for character, digest in characters.items()):
        raise ValueError("scene reference differs from mounted character source")
    checks = ["staging"] + (["identity"] if characters else []) + (["props"] if props else [])
    review = _visual_inspection(page, "visual", checks)
    if review.get("scene_direction_sha256") != page["scene_direction_receipt"]["sha256"]:
        raise ValueError("visual review references a different scene direction")
    # The reviewer examined these staging, identity and prop checks on this final raster.
    # The separate commissioned scene proof supplies their comparison reference.
    _bound_file(base, review, "reviewed_raster_path", "page_sha256")
    proof = _bound_file(base, review, "evidence_path", "evidence_sha256")
    with Image.open(proof) as image:
        image.load()
    if "scene_proof_sha256" in packet and packet["scene_proof_sha256"] != review["evidence_sha256"]:
        raise ValueError("visual evidence differs from the commissioned scene proof")


def validate_selected_page(page, base):
    """Check the selected page and visual-inspection receipts before PDF assembly."""
    base = Path(base).resolve()
    validators = [_verify_phone_review]
    if _has_scene(page):
        validators.append(_verify_scene_review)
    errors = []
    for validator in validators:
        try:
            validator(page, base)
        except (OSError, ValueError, TypeError) as exc:
            errors.append(f"page {page.get('slot')}: {exc}")
    return errors


def validate_character_provenance(manifest, base):
    season, week = manifest.get("season", 2026), manifest.get("week")
    forward = type(season) is int and type(week) is int and (season, week) >= (2026, 13)
    state = manifest.get("publication_state")
    if state not in ("RELEASED", "PUBLISHED") and not (forward and state == "REVIEW"):
        return []
    errors = []
    base = Path(base).resolve()
    for page in manifest.get("pages", []):
        if forward:
            errors.extend(validate_selected_page(page, base))
        ids = page.get("characters") or []
        if not ids:
            continue
        n = page.get("slot")
        receipts = page.get("character_generation_receipts")
        if not isinstance(receipts, list):
            errors.append(f"page {n}: per-subject generation receipts required")
            continue
        seen = set()
        for receipt in receipts:
            if not isinstance(receipt, dict):
                errors.append(f"page {n}: malformed character generation receipt")
                continue
            cid = receipt.get("character_id")
            if cid not in ids or cid in seen:
                errors.append(f"page {n}: unexpected or duplicated character subject")
            seen.add(cid)
            for field in ("owner_id", "canonical_asset_path", "generation_reference_id",
                          "subject_slot", "subject_binding_id", "renderer_route",
                          "mount_receipt_id", "capability_receipt_id", "output_instance_id",
                          "generation_operator_id", "independent_reviewer_id", "reviewed_raster_path"):
                if not isinstance(receipt.get(field), str) or not receipt[field].strip():
                    errors.append(f"page {n}: {cid} missing {field}")
            for field in ("expected_sha256", "mounted_sha256", "raster_sha256"):
                if not isinstance(receipt.get(field), str) or not HEX64.fullmatch(receipt[field]):
                    errors.append(f"page {n}: {cid} invalid {field}")
            if receipt.get("subject_binding_proven") is not True:
                errors.append(f"page {n}: {cid} unproven reference-to-subject binding")
            if receipt.get("raster_qa_decision") != "PASS":
                errors.append(f"page {n}: {cid} failed final-raster inspection")
            if receipt.get("raster_sha256") != page.get("asset_sha256"):
                errors.append(f"page {n}: {cid} final-raster hash mismatch")
            if receipt.get("mounted_sha256") != receipt.get("expected_sha256"):
                errors.append(f"page {n}: {cid} mounted source hash mismatch")
            if receipt.get("independent_reviewer_id") == receipt.get("generation_operator_id"):
                errors.append(f"page {n}: {cid} raster reviewer not independent")
            for path_field, hash_field in (
                ("canonical_asset_path", "expected_sha256"),
                ("reviewed_raster_path", "raster_sha256"),
            ):
                value = receipt.get(path_field)
                if not isinstance(value, str) or not value:
                    continue
                resolved = (base / value).resolve()
                if not resolved.is_relative_to(base) or not resolved.is_file():
                    errors.append(f"page {n}: {cid} missing accessible {path_field}")
                elif HEX64.fullmatch(str(receipt.get(hash_field, ""))) and _sha(resolved) != receipt[hash_field]:
                    errors.append(f"page {n}: {cid} {path_field} bytes mismatch")
        if set(ids) != seen:
            errors.append(f"page {n}: missing generation receipts for {sorted(set(ids)-seen)}")
    return errors


if __name__ == "__main__":
    import sys
    mpath = Path(sys.argv[1]).resolve()
    errors = validate_character_provenance(json.loads(mpath.read_text()), mpath.parent)
    for err in errors:
        print("FAIL:", err)
    if not errors:
        print("PASS: character receipt consistency only; visual/provider authenticity is not machine-certified")
    raise SystemExit(bool(errors))
