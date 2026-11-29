"""Rebuild the director's cut from the checked-in 42.5-second proof and source layers."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
FPS = 32
BASE_HASH = "7aa938d0300b4842911b4c5c22826a94e90a7a4d21a8907490f8caadf5d58ea0"
SOURCES = ("gift", "cake", "face", "score")
BUILDERS = ("gift.py", "cake.py", "build_face.py", "score.py", "mix.py")
EXPECTED_FRAMES = (160, 128, 96, 192)
# The approved proof has closed GOPs at these shot boundaries. Splice complete
# performances directly, and encode only the new shots and shortened insert.
CUT_POINTS = (288, 448, 768, 848, 928, 1072, 1168)
EDIT = (
    ("proof-00", 288),
    ("gift", 160),
    ("proof-02", 320),
    ("pennant", 32),
    ("cake", 128),
    ("proof-05", 144),
    ("face", 96),
    ("score", 192),
)


def probe(path):
    result = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]
    )
    return json.loads(result)["streams"]


def validate_assets():
    for name, frames in zip(SOURCES, EXPECTED_FRAMES):
        path = ROOT / "assets" / f"{name}.mp4"
        stream = next(s for s in probe(path) if s["codec_type"] == "video")
        if int(stream["nb_frames"]) != frames or stream["avg_frame_rate"] != "32/1":
            raise ValueError(f"{name}: expected {frames} frames at 32 fps")
    mix = probe(ROOT / "assets/mix.wav")[0]
    if (
        mix["sample_rate"] != "48000"
        or mix["channels"] != 2
        or int(mix["duration_ts"]) != 2040000
    ):
        raise ValueError("Expected an aligned, 42.5-second stereo master")


def ffmpeg(*args):
    subprocess.run(
        ["ffmpeg", "-nostdin", "-loglevel", "error", "-y", *map(str, args)], check=True
    )


def render(base, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    credits = (ROOT / "inputs/audio/SOUND-CREDITS.txt").read_text()
    with tempfile.TemporaryDirectory(dir=destination.parent) as folder:
        temp = Path(folder)
        ffmpeg(
            "-i",
            base,
            "-map",
            "0:v",
            "-c:v",
            "copy",
            "-f",
            "segment",
            "-segment_frames",
            ",".join(map(str, CUT_POINTS)),
            "-reset_timestamps",
            "1",
            temp / "proof-%02d.mp4",
        )
        for name, frames in EDIT:
            if name.startswith("proof-"):
                actual = next(
                    s
                    for s in probe(temp / (name + ".mp4"))
                    if s["codec_type"] == "video"
                )
                if int(actual["nb_frames"]) != frames:
                    raise ValueError(f"Reference keyframe boundary mismatch in {name}")
                continue
            source = (
                (temp / "proof-03.mp4")
                if name == "pennant"
                else (ROOT / "assets" / (name + ".mp4"))
            )
            # Uniform codec parameters across the new shots also allow playback
            # on hardware decoders with a single 720p output canvas.
            ffmpeg(
                "-i",
                source,
                "-map",
                "0:v",
                "-an",
                "-vf",
                "scale=1280:720:flags=lanczos:out_color_matrix=bt709:out_range=tv,setsar=1",
                "-frames:v",
                frames,
                "-r",
                FPS,
                "-c:v",
                "libx264",
                "-threads",
                "2",
                "-preset",
                "fast",
                "-crf",
                "15",
                "-pix_fmt",
                "yuv420p",
                "-colorspace",
                "bt709",
                "-color_primaries",
                "bt709",
                "-color_trc",
                "bt709",
                "-color_range",
                "tv",
                temp / (name + ".mp4"),
            )
        playlist = temp / "sequence.ffconcat"
        playlist.write_text(
            "ffconcat version 1.0\n"
            + "".join(
                f"file {name}.mp4\nduration {frames / FPS:.6f}\n"
                for name, frames in EDIT
            )
        )
        staged = temp / "render.mp4"
        ffmpeg(
            "-f",
            "concat",
            "-safe",
            "1",
            "-i",
            playlist,
            "-i",
            ROOT / "assets/mix.wav",
            "-i",
            ROOT / "dialogue.srt",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-map",
            "2:s",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-c:s",
            "mov_text",
            "-disposition:s:0",
            "0",
            "-metadata:s:s:0",
            "language=eng",
            "-metadata:s:s:0",
            "handler_name=English captions",
            "-metadata",
            "comment=" + credits,
            "-metadata",
            "title=Many Unhappy Returns | Director’s Cut",
            "-movflags",
            "+faststart",
            staged,
        )
        streams = probe(staged)
        video = next(s for s in streams if s["codec_type"] == "video")
        audio = next(s for s in streams if s["codec_type"] == "audio")
        if (
            int(video["nb_frames"]) != 1360
            or abs(float(audio["duration"]) - 42.5) > 0.001
        ):
            raise ValueError("Master timing does not match locked edit")
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-xerror",
                "-i",
                str(staged),
                "-map",
                "0:v",
                "-map",
                "0:a",
                "-f",
                "null",
                "-",
            ],
            check=True,
        )
        staged.replace(destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--base", type=Path, default=ROOT.parent / "Duckhook-HMB-200-Burger.mp4"
    )
    parser.add_argument(
        "--output", type=Path, default=ROOT / "Duckhook-HMB-Directors-Cut.mp4"
    )
    parser.add_argument(
        "--use-rendered-shots",
        action="store_true",
        help="Use local assets from an earlier build",
    )
    args = parser.parse_args()
    with args.base.open("rb") as base_file:
        base_hash = hashlib.file_digest(base_file, "sha256").hexdigest()
    if base_hash != BASE_HASH:
        raise ValueError("The base cut differs from the screened Week 10 film")
    (ROOT / "assets").mkdir(exist_ok=True)
    if not args.use_rendered_shots:
        for script in BUILDERS:
            subprocess.run([sys.executable, str(ROOT / "src" / script)], check=True)
    validate_assets()
    render(args.base, args.output)


if __name__ == "__main__":
    main()
