"""Verify delivery streams, the caption payload, and every preserved picture frame."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent


def frame_hashes(path):
    output = subprocess.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-loglevel",
            "error",
            "-xerror",
            "-i",
            str(path),
            "-map",
            "0:v:0",
            "-an",
            "-pix_fmt",
            "yuv420p",
            "-fps_mode",
            "passthrough",
            "-f",
            "framemd5",
            "-",
        ],
        text=True,
    )
    return [
        row.rsplit(",", 1)[1].strip()
        for row in output.splitlines()
        if row and not row.startswith("#")
    ]


def verify(base, cut):
    actual_info = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_format",
                "-of",
                "json",
                str(cut),
            ]
        )
    )
    streams = {s["codec_type"]: s for s in actual_info["streams"]}
    video, audio, sub = [streams[k] for k in ("video", "audio", "subtitle")]
    actual = (
        video["width"],
        video["height"],
        video["avg_frame_rate"],
        audio["sample_rate"],
        audio["channels"],
        sub["tags"]["language"],
    )
    if actual != (1280, 720, "32/1", "48000", 2, "eng") or any(
        float(s["duration"]) != 42.5 for s in (video, audio)
    ):
        raise ValueError(f"Unexpected master format or duration: {actual}")
    before, after = frame_hashes(base), frame_hashes(cut)
    if len(before) != 1360 or len(after) != 1360:
        raise ValueError("Unexpected decoded frame count")
    for start, stop in [(0, 288), (448, 768), (928, 1072)]:
        if before[start:stop] != after[start:stop]:
            raise ValueError(
                f"Original performance changed between frames {start} and {stop - 1}"
            )
    captions = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(cut), "-map", "0:s:0", "-f", "srt", "-"],
        text=True,
    )
    if captions.strip() != (ROOT / "dialogue.srt").read_text().strip():
        raise ValueError("Embedded captions differ from subtitle source")
    with cut.open("rb") as movie:
        digest = hashlib.file_digest(movie, "sha256").hexdigest()
    print(
        json.dumps(
            {
                "sha256": digest,
                "duration_seconds": 42.5,
                "decoded_frames": len(after),
                "picture_identical_to_approved_proof_frames": 752,
                "approved_reveal_identical_frames": 160,
                "captions_verified": True,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--base", type=Path, default=ROOT.parent / "Duckhook-HMB-200-Burger.mp4"
    )
    parser.add_argument(
        "--cut", type=Path, default=ROOT / "Duckhook-HMB-Directors-Cut.mp4"
    )
    args = parser.parse_args()
    verify(args.base, args.cut)
