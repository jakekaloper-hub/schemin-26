"""Rebuild the motion memo soundtrack, exact sentence timings and chapter boundaries.

Requires FFmpeg, Python 3, NumPy and SciPy. Default inputs relative to this file.
"""

import json
import subprocess
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
SR = 48000
FPS = 24
STEP = SR // FPS


def read_stereo(path):
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(path),
            "-ar",
            str(SR),
            "-ac",
            "2",
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(raw, "<f4").reshape(-1, 2)


def layout(rows):
    cues = []
    chapter = []
    cursor = 0
    for folio in [19, 20, 21]:
        first = cursor
        cursor += 12  # Half a second before each new narrator entrance.
        for line in (row for row in rows if row["folio"] == folio):
            end = cursor + line["frames"]
            cues.append(
                {k: line[k] for k in ["folio", "kind", "text"]}
                | {"start": cursor / FPS, "end": end / FPS}
            )
            cursor = (
                end
                + {"intro": 10, "title": 13, "body": 9, "result": 10, "stat": 7}[
                    line["kind"]
                ]
            )
        cursor += 24  # At least one second of ambience after the final caption.
        chapter.append({"folio": folio, "start_frame": first, "end_frame": cursor})
    return cues, chapter


def fade(frames):
    return np.sin(np.linspace(0, np.pi / 2, frames, dtype=np.float32)) ** 2


def build():
    lines = json.loads((HERE / "lines.json").read_text())
    cues, chapters = layout(lines)
    (ROOT / "cues.json").write_text(
        json.dumps(cues, indent=2, ensure_ascii=False) + "\n"
    )
    (ROOT / "chapter-times.json").write_text(json.dumps(chapters, indent=2) + "\n")
    samples = chapters[-1]["end_frame"] * STEP
    voice = np.zeros(samples, dtype=np.float32)
    for cue, row in zip(cues, lines):
        rate, dry = wavfile.read(ROOT / "voice-clips" / row["file"])
        assert rate == 24000 and dry.ndim == 1
        dry = signal.resample_poly(dry.astype(np.float32) / 32768, 2, 1)
        dry = signal.sosfilt(
            signal.butter(2, 75, fs=SR, btype="highpass", output="sos"), dry
        ).astype("f")
        # Match active speech across short headings and longer passages.
        active = np.abs(dry) > 0.012
        wanted = 10 ** ((-18.8 if cue["kind"] == "title" else -19.4) / 20)
        gain = wanted / max(0.001, np.sqrt(np.mean(dry[active] ** 2)))
        dry = 0.87 * np.tanh(dry * gain / 0.87)
        start = round(cue["start"] * SR)
        voice[start : start + len(dry)] += dry
    bed = np.zeros((samples, 2), dtype="f")
    room = read_stereo(HERE / "materials/room.flac")
    # Cut between different halves of the room recording under one-second overlaps.
    cross = SR
    offset = 0
    index = 0
    while offset < samples:
        a = (2, 15, 5, 20, 8)[index % 5] * SR
        n = min(SR * 18, len(room) - a, samples - offset)
        piece = room[a : a + n].copy()
        if offset:
            piece[: min(cross, n)] *= fade(cross)[: min(cross, n), None]
        if offset + n < samples:
            piece[-cross:] *= fade(cross)[::-1, None]
        if index % 2:
            piece = piece[:, ::-1]
        bed[offset : offset + n] += piece * 0.39
        if offset + n >= samples:
            break
        offset += n - cross
        index += 1
    foley = read_stereo(HERE / "materials/foley.flac")
    crowd = read_stereo(HERE / "materials/crowd.flac")

    def place(track, source, duration, at, gain):
        a = round(source * SR)
        s = round(at * SR)
        n = min(round(duration * SR), samples - s, len(track) - a)
        bed[s : s + n] += track[a : a + n] * 10 ** (gain / 20)

    for cue in cues:
        text = cue["text"]
        a = cue["start"]
        d = cue["end"] - a
        if text.startswith("The dining hall"):
            place(foley, 3.8, 0.63, a + 0.22 * d, -10)
        elif text.startswith("His Majesty's Blood arrives"):
            place(foley, 0.6, 0.51, a + 0.25 * d, -8)
            place(foley, 12.2, 0.73, a + 0.76 * d, -9)
        elif text.startswith("Dr. Duckhook pulls"):
            place(foley, 5.52, 0.64, a + 0.14 * d, -5)
            place(foley, 14.79, 1.36, a + 2.13 + .79, -6)
            place(foley, 17.9, 0.70, a + 2.13 + 3.90, -7)
        elif text.startswith("The separate birthday cake"):
            place(foley, 28.5, 0.86, a + 0.75 * d, -8)
        elif text.startswith("His Majesty's Blood presses"):
            place(foley, 31, 0.73, a + 1.90, -5)
            place(crowd, 31.68, 6.45, a + 2.60, -7)
    # Very short natural reflections, both dry and reflected voice near center.
    mix = bed.copy()
    mix += voice[:, None]
    for t, g, l in [
        (0.022, 0.041, 0),
        (0.031, 0.039, 1),
        (0.049, 0.014, 1),
        (0.062, 0.013, 0),
    ]:
        delay = round(t * SR)
        mix[delay:, l] += voice[:-delay] * g
    mix[: SR // 3] *= fade(SR // 3)[:, None]
    mix[-SR:] *= fade(SR)[::-1, None]
    pre = ROOT / "audio-src/premix.tmp.wav"
    wavfile.write(pre, SR, mix)
    # Small constant program gain preserves the dynamics of sentence gaps.
    import re

    result = subprocess.run(
        [
            "ffmpeg",
            "-nostats",
            "-i",
            str(pre),
            "-af",
            "ebur128=peak=true",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    ).stderr.split("Summary:")[-1]
    loud = float(re.search(r"I:\s+([\d.-]+) LUFS", result).group(1))
    peak = float(re.search(r"Peak:\s+([\d.-]+) dBFS", result).group(1))
    gain = min(-17.5 - loud, -1.6 - peak)
    mix *= 10 ** (gain / 20)
    wavfile.write(
        ROOT / "audio.wav",
        SR,
        np.rint(np.clip(mix, -0.999, 0.999) * 32767).astype("<i2"),
    )
    pre.unlink()
    print(
        chapters,
        len(cues),
        round(loud + gain, 1),
        "LUFS",
        round(peak + gain, 1),
        "dBTP",
    )


if __name__ == "__main__":
    build()
