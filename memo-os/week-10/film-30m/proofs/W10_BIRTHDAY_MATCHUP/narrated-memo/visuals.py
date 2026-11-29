"""Narrated folio picture edit. All times and media are local; no network access."""

from pathlib import Path
import subprocess
from PIL import Image

SIZE = (746, 560)
FPS = 24
# (cue duration, [(local in-point, shot, source in-point)]). A still holds
# at its final composition, video plays at the original action's real speed.
CUTS = {
    (19, "intro", 0): (2.67, [(0, "room-high", 0)]),
    (19, "title", 0): (1.46, [(0, "room", 0)]),
    (19, "body", 0): (6.08, [(0, "room-motion", 0)]),
    (19, "body", 1): (6.38, [(0, "host", 1)]),
    (19, "body", 2): (7.54, [(0, "arrival", 0), (4.96, "gauntlet", 0.4)]),
    (19, "body", 3): (5.08, [(0, "belt", 0)]),
    (19, "body", 4): (1.92, [(0, "welcome", 1.4)]),
    (20, "title", 0): (1.33, [(0, "ribbon", 1.55)]),
    (20, "body", 0): (7.92, [(0, "ribbon", 2.86), (2.13, "reveal", 0)]),
    (20, "body", 1): (3.21, [(0, "guests", 0)]),
    (20, "body", 2): (2.38, [(0, "guests", 3.20)]),
    (20, "body", 3): (5.62, [(0, "dinner", 0)]),
    (20, "body", 4): (2.62, [(0, "cake", 0)]),
    (21, "title", 0): (1.46, [(0, "cake", 2.62)]),
    (21, "body", 0): (4.29, [(0, "press", 0.65)]),
    (21, "body", 1): (5.58, [(0, "face", 0), (2.65, "vest", 0)]),
    (21, "body", 2): (3.12, [(0, "burger", 0.4)]),
    (21, "body", 3): (4.62, [(0, "cookout", 0)]),
    (21, "body", 4): (5, [(0, "last", 0)]),
}


class Visuals:
    def __init__(self, asset_dir):
        self.assets = Path(asset_dir)
        self.stills = {
            p.stem: Image.open(p).convert("RGB") for p in self.assets.glob("*.jpg")
        }
        self._decoder = None
        self._name = None
        self._index = -1
        self._last = None
        self._eof = False

    def close(self):
        if self._decoder is not None:
            self._decoder.terminate()
            self._decoder.stdout.close()
            self._decoder.wait()
            self._decoder = None
        self._name = None

    def _motion(self, name, sec):
        target = max(0, int(sec * FPS + 1e-5))
        if name != self._name or target < self._index or target > self._index + 30:
            self.close()
            self._decoder = subprocess.Popen(
                [
                    "ffmpeg",
                    "-nostdin",
                    "-loglevel",
                    "error",
                    "-threads",
                    "1",
                    "-ss",
                    f"{target / FPS:.9f}",
                    "-i",
                    str(self.assets / (name + ".mp4")),
                    "-an",
                    "-threads",
                    "1",
                    "-pix_fmt",
                    "rgb24",
                    "-f",
                    "rawvideo",
                    "pipe:1",
                ],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
            )
            self._name = name
            self._index = target - 1
            self._eof = False
            self._last = None
        while not self._eof and self._index < target:
            data = self._decoder.stdout.read(SIZE[0] * SIZE[1] * 3)
            if len(data) != SIZE[0] * SIZE[1] * 3:
                self._eof = True
                if self._last is None and target > 0:
                    # A random-access call may request the intended closing hold.
                    self.close()
                    frames = int(
                        subprocess.check_output(
                            [
                                "ffprobe",
                                "-v",
                                "error",
                                "-select_streams",
                                "v:0",
                                "-show_entries",
                                "stream=nb_frames",
                                "-of",
                                "csv=p=0",
                                str(self.assets / (name + ".mp4")),
                            ]
                        ).strip()
                    )
                    return self._motion(name, (frames - 1) / FPS)
                break
            self._index += 1
            self._last = Image.frombytes("RGB", SIZE, data)
        if self._last is None:
            raise ValueError(f"Empty or unreadable picture asset {name}")
        return self._last.copy()

    def frame(
        self,
        folio: int,
        kind: str,
        body_index: int,
        progress: float,
        elapsed=None,
        duration=None,
    ):
        """Take a cue-relative sample. elapsed and duration, when given, are seconds."""
        key = (int(folio), kind, int(body_index) if kind == "body" else 0)
        nominal, shots = CUTS.get(key, (6, [(0, "last", 0)]))
        run = nominal if duration is None else float(duration)
        t = max(
            0, min(run, float(progress) * run if elapsed is None else float(elapsed))
        )
        start, name, offset = next(shot for shot in reversed(shots) if t >= shot[0])
        if name in self.stills:
            im = self.stills[name]
            # Tiny inward move on the printed panel; each crop remains within the art.
            factor = min(1, t / max(run, 0.01)) * (
                0.018 if kind in ("body", "intro") else 0
            )
            w, h = im.size
            return im.resize(
                SIZE,
                Image.Resampling.LANCZOS,
                box=(
                    w * factor / 2,
                    h * factor / 2,
                    w * (1 - factor / 2),
                    h * (1 - factor / 2),
                ),
            )
        return self._motion(name, offset + t - start)
