import json, sys, subprocess
import numpy as np
from scipy.signal import correlate
from pathlib import Path

p = Path(__file__).parent
lines = json.loads((p / "audio-src/lines.json").read_text())
canonical = {
    str(i["folio"]): {k: v for k, v in i.items() if k != "folio"}
    for i in json.loads((p / "qa-canonical.json").read_text())["pages"]
}
assert canonical == json.loads((p / "copy.json").read_text())
for n, row in canonical.items():
    assert (
        " ".join(
            l["text"] for l in lines if str(l["folio"]) == n and l["kind"] == "body"
        )
        == row["body"]
    )


def decode(f):
    return np.frombuffer(
        subprocess.check_output(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-i",
                f,
                "-map",
                "0:a:0",
                "-ac",
                "1",
                "-ar",
                "8000",
                "-f",
                "f32le",
                "-",
            ]
        ),
        dtype=np.float32,
    ).astype(np.float64)


x = decode(sys.argv[1])
prev = 0
receipt = []
energy = np.r_[0, np.cumsum(x * x)]
for row in lines:
    y = decode(p / "voice-clips" / row["file"])
    y = y - y.mean()
    corr = correlate(x, y, mode="valid", method="fft")
    energy_win = energy[len(y) :] - energy[: -len(y)]
    corr /= np.sqrt(np.maximum(energy_win, 1e-6) * np.dot(y, y))
    best = int(np.argmax(corr))
    val = float(corr[best])
    t = best / 8000
    receipt.append(
        dict(
            folio=row["folio"],
            kind=row["kind"],
            text=row["text"],
            start=t,
            end=(best + len(y)) / 8000,
            correlation=val,
        )
    )
    assert val > 0.3, (t, val, row)
    assert t >= prev - 0.1, (t, prev, row)
    prev = (best + len(y)) / 8000
(p / "qa-voice-coverage.json").write_text(json.dumps(receipt, indent=2))
print(
    "count",
    len(receipt),
    "min corr",
    round(min(r["correlation"] for r in receipt), 3),
    "last",
    round(prev, 3),
)
print(
    [
        (i, round(next(r["start"] for r in receipt if r["folio"] == i), 3))
        for i in [19, 20, 21]
    ]
)
print(receipt[-4:])
