"""Stage a native PNG and a phone proof, then select its independently reviewed revision."""
import argparse
import fcntl
import hashlib
import io
import json
import os
import re
import tempfile
from pathlib import Path

from PIL import Image
from compile_memo_pdf import compile_issue, load_inputs, check_page_reviews, page_lock_evidence, require, sha, validate_playoff_tables, verify
from native_png_contract import validate_png
from reader_handoff import applies, reader_pages, check_assembly
from validate_character_provenance import validate_scene_brief


def install_bytes(path, data):
    """Publish a complete immutable file. Concurrent identical staging is idempotent."""
    with tempfile.NamedTemporaryFile(dir=path.parent) as temp:
        temp.write(data)
        temp.flush()
        os.fsync(temp.fileno())
        try:
            os.link(temp.name, path)
        except FileExistsError:
            require(not path.is_symlink() and path.read_bytes() == data, "STAGED_FILE_CONFLICT")


def candidate_slot(manifest, slot):
    require(applies(manifest.get("week"), manifest.get("season", 2026)), "READER_PLAN_REQUIRED")
    require(manifest.get("publication_state") in ("PLANNED", "REVIEW"), "EDITION_ALREADY_RELEASED")
    pages = reader_pages(manifest)
    require(type(slot) is int and 1 <= slot <= len(pages), "INVALID_READER_SLOT")
    return pages[slot - 1]


def brief(manifest_path, slot):
    manifest = json.loads(manifest_path.read_bytes())
    page = candidate_slot(manifest, slot)
    problems = validate_scene_brief(page, manifest_path.resolve().parent)
    require(not problems, " / ".join(problems))
    return {"slot": slot, "role": page["role"], "scene_direction_receipt": page.get("scene_direction_receipt"),
            "status": "REFERENCE_CHECK_COMPLETE"}


def write_manifest(manifest_path, original, manifest):
    with tempfile.NamedTemporaryFile(dir=manifest_path.parent, delete=False) as temp:
        temp_path = Path(temp.name)
        try:
            temp.write((json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode())
            temp.flush()
            os.fsync(temp.fileno())
            require(manifest_path.read_bytes() == original, "MANIFEST_CHANGED_DURING_SELECTION")
            os.replace(temp_path, manifest_path)
        finally:
            temp_path.unlink(missing_ok=True)


def assemble(manifest_path, output):
    root = manifest_path.resolve().parent
    require(not output.is_absolute() and (root / output).resolve().is_relative_to(root)
            and output.suffix.lower() == ".pdf", "OUTPUT_MUST_BE_A_CANDIDATE_PDF")
    output = (root / output).resolve()
    with (root / ".memo-selection.lock").open("a") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX)
        original = manifest_path.read_bytes()
        manifest = json.loads(original)
        candidate_slot(manifest, 1)
        receipt = output.with_suffix(".receipt.json")
        reused = output.exists()
        if not reused:
            compile_issue(root, manifest_path, output, manifest["week"], manifest["expected_pages"])
        else:
            sources = load_inputs(root, manifest, manifest["week"], manifest["expected_pages"])
        require(receipt.is_file(), "ASSEMBLY_RECEIPT_REQUIRED")
        manifest.update(pdf_path=str(output.relative_to(root)), pdf_page_count=manifest["expected_pages"],
                        published_artifact_sha256=sha(output), assembly_receipt_path=str(receipt.relative_to(root)),
                        assembly_receipt_sha256=sha(receipt))
        record = check_assembly(manifest, root, output)
        if reused:
            attempts = record.get("quality_attempts")
            require(isinstance(attempts, list) and attempts and isinstance(attempts[-1], dict)
                    and attempts[-1].get("quality") in (97, 94, 90, 85), "ASSEMBLY_QUALITY_MISSING")
            with tempfile.TemporaryDirectory(dir=root) as temporary:
                verify(output, sources, Path(temporary), attempts[-1]["quality"])
        write_manifest(manifest_path, original, manifest)
        return {"pdf_path": manifest["pdf_path"], "sha256": manifest["published_artifact_sha256"],
                "status": "ASSEMBLED_FOR_REVIEW"}


def stage(manifest_path, slot, source):
    root = manifest_path.resolve().parent
    brief(manifest_path, slot)
    manifest = json.loads(manifest_path.read_bytes())
    # Validate the very same bytes that are archived and shown for review.
    with tempfile.NamedTemporaryFile(dir=root, suffix=".png") as snapshot:
        data = source.read_bytes()
        snapshot.write(data)
        snapshot.flush()
        validate_png(snapshot.name)
        with Image.open(snapshot.name) as image:
            image.load()
            preview = image.convert("RGB").resize((390, round(390 * image.height / image.width)),
                                                   Image.Resampling.LANCZOS)
    digest = hashlib.sha256(data).hexdigest()
    folder = root / "candidates"
    folder.mkdir(exist_ok=True)
    require(not folder.is_symlink(), "UNSAFE_CANDIDATE_DIRECTORY")
    stem = f"W{manifest['week']:02d}-P{slot:02d}-{digest}"
    master = folder / (stem + ".png")
    mobile = folder / (stem + "-390.png")
    buffer = io.BytesIO()
    preview.save(buffer, format="PNG")
    install_bytes(master, data)
    install_bytes(mobile, buffer.getvalue())
    return {"asset_path": str(master.relative_to(root)), "asset_sha256": digest,
            "mobile_proof_path": str(mobile.relative_to(root)), "mobile_proof_sha256": sha(mobile)}


def select(manifest_path, slot, digest, lock_name, previous):
    """Compare-and-set prevents a later approval from silently replacing another selection."""
    require(isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest), "INVALID_DIGEST")
    manifest_path = manifest_path.resolve()
    root = manifest_path.parent
    with (root / ".memo-selection.lock").open("a") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX)
        original = manifest_path.read_bytes()
        manifest = json.loads(original)
        page = candidate_slot(manifest, slot)
        week = manifest["week"]
        folio = f"P{slot:02d}"
        master = root / "candidates" / f"W{week:02d}-{folio}-{digest}.png"
        require(master.resolve().is_relative_to(root) and master.is_file() and sha(master) == digest,
                "STAGED_SOURCE_MISSING_OR_CHANGED")
        validate_png(master)
        lock = (root / lock_name).resolve()
        require(not Path(lock_name).is_absolute() and lock.is_relative_to(root) and lock.is_file(),
                "UNSAFE_PAGE_LOCK_RECEIPT")
        ref = {"path": lock_name, "sha256": sha(lock)}
        page_lock_evidence(root, {"page_lock_receipt": ref}, week, folio, digest, page["role"])
        prior = page.get("asset_sha256")
        if prior == digest and page.get("page_lock_receipt") == ref:
            check_page_reviews(page, root)
            return {"slot": slot, "asset_sha256": digest, "changed": False}
        require(prior == previous, "SELECTION_CHANGED_SUPPLY_CURRENT_DIGEST")
        require(all(p is page or p.get("asset_sha256") != digest for p in manifest["pages"]),
                "DUPLICATE_SOURCE_HASH")
        prior_reviews = [r for r in page.get("review_receipts", [])
                         if r.get("page_sha256") == digest and r.get("scope") not in {"visual", "mobile"}]
        lock_bytes = lock.read_bytes()
        require(hashlib.sha256(lock_bytes).hexdigest() == ref["sha256"], "PAGE_LOCK_RECEIPT_HASH_MISMATCH")
        page.update(asset_path=str(master.relative_to(root)), asset_sha256=digest, page_lock_receipt=ref,
                    review_receipts=prior_reviews + json.loads(lock_bytes)["review_receipts"])
        check_page_reviews(page, root)
        if slot in (manifest.get("league_playoff_table_slots") or []) or "playoff_table" in page:
            errors = validate_playoff_tables({**manifest, "pages": [page],
                                              "league_playoff_table_slots": [slot]}, root)
            require(not errors, " / ".join(errors))
        for key in ("pdf_path", "pdf_page_count", "published_artifact_sha256", "assembly_receipt_path",
                    "assembly_receipt_sha256", "umpire_receipt", "independent_umpire_approval", "league_delivery"):
            manifest.pop(key, None)
        write_manifest(manifest_path, original, manifest)
        return {"slot": slot, "asset_sha256": digest, "changed": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--slot", type=int)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("brief")
    commands.add_parser("assemble").add_argument("output", type=Path)
    commands.add_parser("stage").add_argument("png", type=Path)
    choice = commands.add_parser("select")
    choice.add_argument("--sha256", required=True)
    choice.add_argument("--page-lock", required=True)
    choice.add_argument("--replaces", help="Current selected digest when replacing a revision")
    args = parser.parse_args()
    try:
        if args.command == "assemble":
            result = assemble(args.manifest, args.output)
        elif args.command == "brief":
            result = brief(args.manifest, args.slot)
        elif args.command == "stage":
            result = stage(args.manifest, args.slot, args.png)
        else:
            result = select(args.manifest, args.slot, args.sha256, args.page_lock, args.replaces)
        print(json.dumps(result, indent=2))
    except (OSError, ValueError) as error:
        parser.exit(2, f"BLOCKED: {error}\n")
