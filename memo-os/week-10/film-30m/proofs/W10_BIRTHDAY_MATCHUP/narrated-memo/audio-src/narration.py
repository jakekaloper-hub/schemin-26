"""Extract publication_copy from a frozen Schemin revision and render local Kokoro sentence takes.

Set PYTHONPATH for the installed kokoro_onnx runtime. Supply a Kokoro-82M ONNX
model and styles NPZ with af_heart. The resulting WAV takes are padded to 24 fps.
"""

import argparse
import json
from pathlib import Path
import re
import subprocess
import wave
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
REV = "944530583902fb8cb0ff93f5ad0fdd3f2baf1cf9"
SPOKEN = {
    "Dr.": "Doctor",
    " vs ": " versus ",
    "200": "two hundred",
    "42.86": "forty-two point eight six",
    "36.90": "thirty-six point nine zero",
    "34.10": "thirty-four point one zero",
    "26.00": "twenty-six point zero zero",
    "208.76": "two hundred eight point seven six",
    "127.67": "one hundred twenty-seven point six seven",
    "81.09": "eighty-one point zero nine",
    "6–4": "six and four",
    "D/ST": "defense and special teams",
    "BURGER": "burger",
    "Chuba": "Choo-buh",
    "Jaxon Smith-Njigba": "Jackson Smith En-jig-buh",
}


def spoken(text):
    for src in sorted(SPOKEN, key=len, reverse=True):
        text = text.replace(src, SPOKEN[src])
    return text.rstrip(";")


def pieces(f, copy):
    if f == 19:
        yield "intro", copy["deck"]
    yield "title", copy["headline"]
    for line in re.split(r"(?<!Dr\.)(?<=\.)\s+", copy["body"]):
        yield "body", line
    if "result" in copy:
        r = copy["result"]
        yield (
            "result",
            f"FINAL: {r['winner']} {r['winner_points']}, {r['loser']} {r['loser_points']}.",
        )
        yield (
            "result",
            f"{r['winner']} {r['winner_record']}, {r['loser']} {r['loser_record']}, margin {r['margin']}.",
        )
        for item in re.findall(r"[^;]+(?:;|$)", copy["football_context"]):
            yield "stat", item.strip()


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--repo", type=Path)
    args.add_argument("--revision", default=REV)
    args.add_argument("--model", type=Path, required=True)
    args.add_argument("--styles", type=Path, required=True)
    opt = args.parse_args()
    if opt.repo:
        copy = {
            str(f): json.loads(
                subprocess.check_output(
                    [
                        "git",
                        "-C",
                        str(opt.repo),
                        "show",
                        opt.revision
                        + f":memo-os/week-10/preproduction/render-inputs/W10-P{f}/request.json",
                    ]
                )
            )["publication_copy"]
            for f in (19, 20, 21)
        }
        (ROOT / "copy.json").write_text(
            json.dumps(copy, ensure_ascii=False, indent=2) + "\n"
        )
    else:
        copy = json.loads((ROOT / "copy.json").read_text())
    import onnxruntime as ort
    from kokoro_onnx import Kokoro

    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 1
    options.log_severity_level = 3
    k = Kokoro.from_session(
        ort.InferenceSession(
            str(opt.model), options, providers=["CPUExecutionProvider"]
        ),
        str(opt.styles),
    )
    folder = ROOT / "voice-clips"
    folder.mkdir(exist_ok=True)
    plan = []
    for folio in (19, 20, 21):
        for ix, (kind, text) in enumerate(pieces(folio, copy[str(folio)]), 1):
            path = folder / f"{folio}-{ix:02d}.wav"
            if not path.exists():
                speech, sr = k.create(
                    spoken(text), voice="af_heart", speed=1.00, lang="en-us"
                )
                # Retain original breath at clause endings; remove long generated silence.
                hot = np.flatnonzero(np.abs(speech) > 0.003)
                if len(hot):
                    speech = speech[
                        max(0, int(hot[0]) - round(sr * 0.043)) : min(
                            len(speech), int(hot[-1]) + round(sr * 0.115)
                        )
                    ]
                block = sr // 24
                speech = np.pad(speech, (0, (-len(speech)) % block))
                with wave.open(str(path), "wb") as w:
                    w.setparams((1, 2, sr, 0, "NONE", "PCM"))
                    w.writeframes(
                        np.rint(np.clip(speech, -0.999, 0.999) * 32767)
                        .astype("<i2")
                        .tobytes()
                    )
            with wave.open(str(path)) as w:
                frames = round(24 * w.getnframes() / w.getframerate())
            plan.append(
                dict(folio=folio, kind=kind, text=text, frames=frames, file=path.name)
            )
            print(path.name, frames, flush=True)
    (ROOT / "audio-src/lines.json").write_text(
        json.dumps(plan, ensure_ascii=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
