"""Build the 42.5-second v2 stereo mix from four lossless v1 stems.

Run with Python 3, NumPy and FFmpeg. The default paths resolve from this
file, so the complete project can move intact between machines.
"""

import argparse
from pathlib import Path
import subprocess
import wave

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
RATE = 48000
SAMPLES = 2040000
LINE_START = 34.10
LINE_END = 35.615


def frame(seconds):
    return round(seconds * RATE)


def stem(path):
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-i",
            str(path),
            "-f",
            "s16le",
            "-acodec",
            "pcm_s16le",
            "-ar",
            str(RATE),
            "-ac",
            "2",
            "-",
        ]
    )
    data = np.frombuffer(raw, dtype="<i2").reshape(-1, 2).astype(float)
    if len(data) != SAMPLES:
        raise ValueError(f"{path.name} has {len(data)} samples, expected {SAMPLES}")
    return data


def move_cue(foley, previous, duration, new):
    # The isolated cues include their short stereo reflections.
    start, length, target = frame(previous), frame(duration), frame(new)
    cue = foley[start : start + length].copy()
    foley[start : start + length] = 0
    foley[target : target + length] += cue


def release_ribbon(foley):
    # Finger against satin, then a short silky unthreading. Reflections give
    # the gesture the same room perspective as the other effects.
    rng = np.random.default_rng(206)
    duration = 0.63
    time = np.arange(frame(duration)) / RATE
    noise = rng.normal(size=len(time))
    coarse = np.convolve(noise, np.ones(25) / 25, mode="same")
    fine = np.convolve(noise, np.ones(4) / 4, mode="same")
    envelope = (
        0.48 * np.exp(-(((time - 0.12) / 0.055) ** 2))
        + np.exp(-(((time - 0.33) / 0.085) ** 2))
        + 0.26 * np.exp(-(((time - 0.45) / 0.035) ** 2))
    )
    soft_pull = (fine - coarse) * envelope
    soft_pull *= np.sin(np.pi * time / duration) ** 2
    soft_pull *= 32767 * 10 ** (-21 / 20) / np.max(np.abs(soft_pull))
    for delay, left, right in [(0, 0.90, 1), (0.028, 0.10, 0.05), (0.071, 0.04, 0.075)]:
        start = frame(12.66 + delay)
        foley[start : start + len(time)] += soft_pull[:, None] * [left, right]


def render(inputs):
    room, dialogue, foley, crowd = [
        stem(inputs / (name + ".flac"))
        for name in ("room", "dialogue", "foley", "crowd")
    ]
    move_cue(foley, 12.2, 0.76, 11.20)  # Parcel settles before the ribbon insert.
    move_cue(foley, 25.475, 1.19, 24.45)  # Offscreen glass under the pennant.
    move_cue(foley, 28.5, 0.89, 27.23)  # Cake board slips clear of stand.
    release_ribbon(foley)
    time = np.arange(SAMPLES) / RATE
    attenuation = np.interp(
        time,
        [LINE_START - 0.19, LINE_START, LINE_END, LINE_END + 0.38],
        [0, -5.5, -5.5, 0],
    )
    crowd *= (10 ** (attenuation / 20))[:, None]
    return room + dialogue + foley + crowd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, default=PROJECT / "inputs/audio")
    parser.add_argument("--out", type=Path, default=PROJECT / "assets/mix.wav")
    args = parser.parse_args()
    mix = render(args.inputs)
    if np.max(np.abs(mix)) >= 32767:
        raise ValueError("Mix exceeds signed 16-bit headroom")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(args.out), "wb") as output:
        output.setparams((2, 2, RATE, 0, "NONE", "not compressed"))
        output.writeframes(np.rint(mix).astype("<i2").tobytes())


if __name__ == "__main__":
    main()
