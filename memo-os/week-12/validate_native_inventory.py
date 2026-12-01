"""Reconcile the official Week 12 physical folios. This does not issue an approval.

Paths in the inventory and page receipts are relative to the asset/repository root.
The release manifest points to the completed inventory in release_receipt_refs.
Use a staged asset checkout when native bytes are stored outside Git. Each folio
binds the native_file/native_sha256 and its independent_native_inspection_receipt
by inspection_receipt_sha256. The reviewer_id on that receipt must differ from
the row's producer_id. Receipt fields page_id, png_sha256, page_lock,
full_res_manual_pixel_review, mobile_390px_manual_review, mobile_file and
mobile_sha256 tie the recorded page lock to the bytes. Authentication of the
actual reviewer, Steward and Founder remains an upstream production duty.
"""

import argparse
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

WEEK = Path("memo-os/week-12")
REGISTER = WEEK / "W12_PROVISIONAL_PAGE_PACKET_REGISTER_2026-11-25.json"
BASELINE = WEEK / "production-evidence/pre-png-audit-2026-11-30/physical_inventory.json"
ISSUE = "memo.2026.week-12"
BASE_IDS = [f"W12-P{number:02d}" for number in range(1, 35)]


def read_object(path):
    value = json.loads(path.read_bytes())
    if not isinstance(value, dict):
        raise ValueError("expected a JSON object")
    return value


def asset(root, ref):
    root = root.resolve()
    if not isinstance(ref, str) or not ref or Path(ref).is_absolute():
        raise ValueError("missing or invalid file reference")
    path = (root / ref).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError("referenced file unavailable")
    return path


def image_digest(path, native):
    from PIL import Image

    data = path.read_bytes()
    with Image.open(BytesIO(data)) as image:
        if native:
            if image.format != "PNG" or image.size != (1080, 1920):
                raise ValueError("expected a native 1080x1920 PNG")
        elif image.format != "PNG" or image.width != 390 or image.height not in (693, 694):
            raise ValueError("expected a proportional 390px PNG proof")
        if getattr(image, "n_frames", 1) != 1:
            raise ValueError("expected one flattened frame")
        image.verify()
    with Image.open(BytesIO(data)) as image:
        image.load()
        image.convert("RGB").load()
    return sha256(data).hexdigest()


def verify_page(root, row, packet, seen):
    if not row.get("native_file"):
        return "native_file_missing"
    try:
        digest = image_digest(asset(root, row["native_file"]), native=True)
        if digest != row.get("native_sha256"):
            raise ValueError("native digest mismatch")
        if digest in seen:
            raise ValueError("duplicate native image")
        seen.add(digest)
        if row.get("render_authorized") is not True or packet.get("render_authorized") is not True:
            raise ValueError("render authorization missing")
        receipt_path = asset(root, row.get("independent_native_inspection_receipt"))
        receipt_bytes = receipt_path.read_bytes()
        if sha256(receipt_bytes).hexdigest() != row.get("inspection_receipt_sha256"):
            raise ValueError("inspection receipt digest mismatch")
        receipt = json.loads(receipt_bytes)
        if not isinstance(receipt, dict):
            raise ValueError("inspection receipt must be an object")
        reviewer = receipt.get("reviewer_id")
        producer = row.get("producer_id")
        if not all(isinstance(person, str) and person.strip() for person in (reviewer, producer)):
            raise ValueError("missing producer or reviewer identity")
        if reviewer.strip().casefold() == producer.strip().casefold():
            raise ValueError("independent reviewer required")
        if (receipt.get("page_id") != row["page_id"] or receipt.get("png_sha256") != digest
                or receipt.get("page_lock") != "PASS"
                or receipt.get("full_res_manual_pixel_review") is not True
                or receipt.get("mobile_390px_manual_review") is not True):
            raise ValueError("independent page inspection unbound or incomplete")
        mobile = asset(root, receipt.get("mobile_file"))
        if image_digest(mobile, native=False) != receipt.get("mobile_sha256"):
            raise ValueError("phone proof digest mismatch")
        from PIL import Image, ImageChops
        with Image.open(asset(root, row["native_file"])) as master, Image.open(mobile) as phone:
            expected = master.convert("RGB").resize(phone.size, Image.Resampling.BICUBIC)
            if ImageChops.difference(expected, phone.convert("RGB")).getbbox():
                raise ValueError("phone proof is not the deterministic derivative of the native image")
    except (ImportError, OSError, ValueError, SyntaxError) as exc:
        return str(exc)
    return None


def inspect(root, register, inventory):
    root = root.resolve()
    pages = register.get("pages")
    rows = inventory.get("folios")
    groups = {"register": pages, "inventory": rows}
    errors = []
    ids = {}
    for name, group in groups.items():
        if not isinstance(group, list) or any(not isinstance(row, dict) for row in group):
            errors.append(f"{name} has no valid page list")
            group = []
        ids[name] = [row.get("page_id") for row in group]
        if any(not isinstance(i, str) or not i for i in ids[name]):
            errors.append(f"{name} contains an invalid page ID")
        elif len(ids[name]) != len(set(ids[name])):
            errors.append(f"{name} contains duplicate page IDs")
    if register.get("issue_id") != ISSUE or ids["register"] != BASE_IDS:
        errors.append("register does not preserve the Week 12 base folios in order")
    if ids["register"] != ids["inventory"]:
        errors.append("physical folio order or coverage differs from register")
    seen = set()
    status = {}
    if not errors:
        for packet, row in zip(pages, rows):
            status[row["page_id"]] = verify_page(root, row, packet, seen)
    blocked = {page: reason for page, reason in status.items() if reason}
    return {"state": "HOLD" if errors or blocked else "PHYSICAL_INVENTORY_VERIFIED",
            "registered_folios": len(ids["register"]), "listed_folios": len(ids["inventory"]),
            "unique_native_files_verified": len(seen), "folios_with_inspection_evidence": len(status) - len(blocked),
            "errors": errors, "blocked_by_reason": dict(Counter(blocked.values())), "blocked_folios": blocked}


def release_errors(root, references):
    """Bind the manifest entry to the physical inventory at its declared reference."""
    if not isinstance(references, list):
        return ["Week 12 release requires physical inventory evidence"]
    inventories = []
    for ref in references:
        try:
            path = asset(root.resolve(), ref)
            if path.suffix == ".json":
                doc = read_object(path)
                if "folios" in doc:
                    inventories.append(doc)
        except (OSError, ValueError):
            continue
    if len(inventories) != 1:
        return ["Week 12 release requires one unambiguous physical inventory in release_receipt_refs"]
    try:
        result = inspect(root, read_object(root / REGISTER), inventories[0])
    except (OSError, ValueError) as exc:
        return [f"Week 12 page register unavailable: {exc}"]
    if result["state"] == "PHYSICAL_INVENTORY_VERIFIED":
        return []
    return [f"Week 12 physical inventory HOLD: {result['errors']} {result['blocked_by_reason']}"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--inventory", type=Path, default=BASELINE)
    args = parser.parse_args()
    try:
        report = inspect(args.root, read_object(args.root / REGISTER), read_object(args.root / args.inventory))
    except (OSError, ValueError) as exc:
        report = {"state": "HOLD", "errors": [str(exc)]}
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["state"] == "PHYSICAL_INVENTORY_VERIFIED" else 2)
