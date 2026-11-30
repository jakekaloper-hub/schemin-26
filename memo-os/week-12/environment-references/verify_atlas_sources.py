"""Replay the Week 12 artwork-source checks with the two registered ZIPs and Pillow."""
import argparse
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

from PIL import Image

ISSUE = Path(__file__).resolve().parents[1]
ROOT = ISSUE.parents[1]


def load(path):
    return json.loads(path.read_bytes())


def require(condition, location):
    if not condition:
        raise ValueError(f"Source check failed: {location}")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check_archive(path, spec):
    require(path.stat().st_size == spec["bytes"], path.name + " size")
    require(sha(path.read_bytes()) == spec["sha256"], path.name + " digest")


def decode(data, expected_hash, label):
    require(sha(data) == expected_hash, label + " digest")
    with Image.open(io.BytesIO(data)) as image:
        require(image.format == "PNG", label + " format")
        return image.convert("RGBA")


def compare_crop(source, data, entry, label):
    detail = decode(data, entry["sha256"], label)
    box = entry["crop_xyxy"]
    require(0 <= box[0] < box[2] <= source.width and 0 <= box[1] < box[3] <= source.height, label + " bounds")
    pixels = source.crop(tuple(box))
    require(pixels.size == detail.size and pixels.tobytes() == detail.tobytes(), label + " pixels")


def verify(input_pack, detail_pack):
    controls = load(ISSUE / "W12_ISOLATED_REFERENCE_MOUNT_PREFLIGHT_2026-11-28.json")
    details = load(ISSUE / "W12_ATLAS_SOURCE_DETAIL_REFERENCE_RECEIPT_2026-11-28.json")
    pages = load(ISSUE / "W12_PROVISIONAL_PAGE_PACKET_REGISTER_2026-11-25.json")["pages"]
    check_archive(input_pack, controls["archive"])
    check_archive(detail_pack, details["archive"])
    chapter_pages = {page["page_id"]: page for page in pages if page["page_role"].startswith("matchup_")}
    bindings, anchors, sources = {}, {}, {}
    with ZipFile(input_pack) as archive:
        for intent in controls["intents"]:
            scene = intent["scene_id"]
            source_hash, = intent["expected_reference_hashes"]
            candidate = intent["candidate_id"]
            entry = intent["source_path"]
            archived = json.loads(archive.read(f"{scene}/INTENT.json"))
            for field in ("scene_id", "candidate_id", "generation_intent_id", "expected_reference_ids", "expected_reference_hashes", "source_path"):
                require(archived[field] == intent[field], f"{scene} {field}")
            data = archive.read(entry)
            image = decode(data, source_hash, entry)
            require(image.size == tuple(intent["source_dimensions"]) and len(data) == intent["source_size_bytes"], entry + " geometry/size")
            packet = load(ISSUE / "environment-references" / candidate / "PACKET.json")
            require(packet["location_id"] == candidate, candidate)
            actual_ids = [folio["page_id"] for folio in packet["folio_bindings"]]
            require(len(actual_ids) == 3 and len(set(actual_ids)) == 3, candidate + " folios")
            for folio in actual_ids:
                page = chapter_pages[folio]
                require(page["planning_binding"]["candidate_id"] == page["encounter"]["planning_candidate_id"] == candidate, folio)
            bindings[scene] = actual_ids
            anchors[scene] = source_hash
            sources[source_hash] = image
        require(set(bindings) == {f"G{i:02d}" for i in range(1, 7)}, "six unique scenes")
        all_ids = [folio for group in bindings.values() for folio in group]
        require(len(all_ids) == 18 and set(all_ids) == set(chapter_pages), "18 scene folios")
        reverse = controls["comparison_only"]
        decode(archive.read(reverse["path"]), reverse["sha256"], reverse["path"])
    matched, prior = [], []
    with ZipFile(detail_pack) as archive:
        for entry in details["assets"]:
            path = entry["archive_path"]
            data = archive.read(path)
            require(len(data) == entry["bytes"], path + " size")
            if entry["parent_sha256"] == anchors[entry["g"]]:
                compare_crop(sources[entry["parent_sha256"]], data, entry, path)
                matched.append(path)
            else:
                decode(data, entry["sha256"], path)
                prior.append(path)
    swamp = load(ISSUE / "environment-references/CAND-W12-MUD-HUNTING-CABIN/PACKET.json")["working_anchor_details"]
    require(swamp["parent_sha256"] == anchors["G02"], "current G02 anchor")
    rebuilt = []
    for entry in swamp["files"]:
        path = ROOT / entry["path"]
        data = path.read_bytes()
        require(len(data) == entry["size_bytes"], path.name + " size")
        compare_crop(sources[swamp["parent_sha256"]], data, entry, path.name)
        rebuilt.append(entry["path"])
    return {"working_source_sha256": anchors, "page_bindings": bindings, "comparison_only_sha256": reverse["sha256"],
            "archived_details_matching_current_parent_pixels": matched, "archived_details_from_previous_parents": prior,
            "current_source_details_verified_in_repository": rebuilt}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("isolated_inputs", type=Path)
    parser.add_argument("source_details", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.isolated_inputs, args.source_details), indent=2))
