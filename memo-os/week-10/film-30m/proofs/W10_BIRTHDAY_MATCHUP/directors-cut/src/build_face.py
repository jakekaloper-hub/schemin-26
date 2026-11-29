"""Articulate a response from the first cake-approach image using sampled cake on the contact plate."""

from pathlib import Path
import json, hashlib, subprocess
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates

BASE = Path(__file__).resolve().parents[1]
inputs = BASE / "inputs"
assets = BASE / "assets"
assets.mkdir(exist_ok=True)
clean = Image.open(inputs / "face-clean.png").convert("RGB")
contact = Image.open(inputs / "face-frosting.png").convert("RGB")
w, h = clean.size
# Source texture spans side piping on the lighted upper face of the canonical cake.
tile = np.array(
    contact.crop((521, 129, 554, 208)).resize((66, 100), Image.Resampling.BICUBIC)
).astype("float32")
tile = np.concatenate((tile, tile[:, ::-1]), axis=1)
tile = np.concatenate((tile, tile[::-1]), axis=0)
yy, xx = np.mgrid[:h, :w]
noise = np.random.default_rng(23189)
m = Image.new("L", (w, h))
draw = ImageDraw.Draw(m)
# Streaks radiate from the point of the press; keep pupil and silhouette readable.
regions = [
    [
        (399, 183),
        (412, 177),
        (424, 175),
        (432, 180),
        (449, 174),
        (459, 177),
        (461, 181),
        (451, 186),
        (441, 189),
        (439, 197),
        (435, 196),
        (431, 189),
        (419, 190),
        (414, 195),
        (408, 191),
        (398, 191),
    ],
    [
        (452, 170),
        (459, 162),
        (464, 150),
        (469, 141),
        (473, 120),
        (477, 117),
        (480, 124),
        (477, 136),
        (481, 144),
        (477, 153),
        (484, 159),
        (479, 165),
        (483, 172),
        (475, 177),
        (465, 171),
        (461, 174),
    ],
    [
        (489, 176),
        (498, 177),
        (509, 182),
        (522, 177),
        (535, 182),
        (549, 182),
        (555, 189),
        (573, 189),
        (577, 195),
        (568, 196),
        (580, 205),
        (576, 211),
        (565, 205),
        (561, 216),
        (557, 216),
        (554, 207),
        (552, 198),
        (542, 197),
        (538, 204),
        (533, 203),
        (532, 192),
        (519, 194),
        (516, 189),
        (506, 189),
        (497, 184),
    ],
    [
        (575, 214),
        (584, 207),
        (596, 210),
        (600, 215),
        (594, 225),
        (598, 232),
        (594, 237),
        (588, 231),
        (581, 241),
        (577, 241),
        (577, 229),
        (569, 228),
    ],
    [
        (409, 305),
        (421, 301),
        (431, 303),
        (437, 297),
        (443, 299),
        (446, 305),
        (439, 311),
        (426, 309),
        (419, 315),
        (413, 312),
    ],
    [
        (500, 317),
        (507, 307),
        (515, 307),
        (517, 313),
        (526, 311),
        (529, 318),
        (523, 321),
        (519, 333),
        (514, 336),
        (510, 331),
        (506, 341),
        (502, 339),
        (502, 327),
        (497, 326),
    ],
    [
        (427, 352),
        (435, 343),
        (444, 344),
        (449, 350),
        (444, 355),
        (447, 361),
        (442, 370),
        (437, 369),
        (431, 377),
        (428, 375),
        (432, 360),
        (427, 360),
    ],
]
for poly in regions:
    draw.polygon(poly, fill=255)
for cx, cy, rx, ry, n in [
    (443, 181, 33, 12, 25),
    (472, 148, 10, 26, 21),
    (544, 190, 45, 12, 30),
    (588, 218, 13, 32, 25),
    (514, 322, 18, 18, 22),
    (441, 354, 18, 20, 18),
]:
    for _ in range(n):
        x = int(noise.normal(cx, rx / 1.5))
        y = int(noise.normal(cy, ry / 1.5))
        r = noise.uniform(0.5, 2.5)
        if (500 < x < 555 and y < 177) or (439 < x < 455 and y < 169):
            continue
        draw.ellipse((x - r, y - r, x + r, y + r * 0.8), fill=255)
a = np.array(m, dtype="float32") / 255
rag = gaussian_filter(noise.random((h, w)).astype("float32"), 1) * 3 - 1.5
a = map_coordinates(
    a, [yy + rag * 2, xx + np.roll(rag, 12, axis=0) * 2], order=1, mode="nearest"
)
a = gaussian_filter(a, 0.55)
shadow = gaussian_filter(np.roll(a, (2, 1), axis=(0, 1)), 1.45) * 0.55
photo = np.array(clean).astype(float) * (1 - shadow[:, :, None])
tex = tile[(yy * 2 + xx // 7) % tile.shape[0], (xx * 2 + yy // 9) % tile.shape[1]]
# Upper edge catches warm light and lower edges are in relief.
height = gaussian_filter(a, 1.3)
dy, dx = np.gradient(height)
ridge = np.clip(1 + (dy * 0.35 + dx * 0.19), 0.80, 1.16)
tex = np.clip(tex * ridge[:, :, None], 0, 255)
photo = (photo * (1 - a[:, :, None]) + tex * a[:, :, None]).astype("uint8")


def env(x, c, width):
    return np.exp(-(((x - c) / width) ** 2))


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def pulse(t, c, width):
    return np.exp(-0.5 * ((t - c) / width) ** 2)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


# A mostly closed bill at rest; timed apertures use the beats of "Hap-py birth-day to me".
beats = [
    (0.68, 0.067, 0.79),
    (0.87, 0.06, 0.49),
    (1.12, 0.09, 0.93),
    (1.39, 0.08, 0.66),
    (1.68, 0.062, 0.51),
    (1.94, 0.1, 0.72),
]
X = xx.astype("float32")
Y = yy.astype("float32")
# Trace the visible mouth wedge rather than pivoting the entire face.
keys = [362, 390, 408, 420, 438, 460, 488, 518, 540, 561, 579]
upper = np.interp(xx[0], keys, [221, 233, 239, 239, 238, 236, 233, 231, 225, 218, 217])
lower = np.interp(xx[0], keys, [224, 246, 304, 313, 314, 309, 298, 274, 257, 242, 222])
ap = (lower - upper).clip(3)
mouthweight = smooth((X - 391) / 33) * smooth((580 - X) / 37)
fps = 32
dest = assets / "face.mp4"
encoder = subprocess.Popen(
    [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "704x396",
        "-r",
        str(fps),
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "16",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(dest),
    ],
    stdin=subprocess.PIPE,
)
for i in range(96):
    t = i / fps
    op = 0.34 + 0.72 * sum(amp * pulse(t, ct, width) for ct, width, amp in beats)
    op += 0.08 * pulse(t, 0, 0.13)
    closure = (1 - min(op, 0.99)) * ap * mouthweight
    # Warp the original open lower jaw and compress the aperture, with an anchored neckline.
    new_lower = lower - closure
    srcy = Y.copy()
    inside = (Y > upper) & (Y <= new_lower)
    srcy = np.where(
        inside, upper + (Y - upper) * ap / np.maximum(2, new_lower - upper), srcy
    )
    below = (Y > new_lower) & (Y < lower + 70)
    srcy = np.where(
        below,
        Y + closure * (1 - (Y - new_lower) / np.maximum(1, lower + 70 - new_lower)),
        srcy,
    )
    # A brief, slightly asymmetric blink before the first word and a half blink as he settles.
    for ex, ey, rx, ry in [(529, 155, 28, 24), (446, 161, 8, 14)]:
        strength = 0.74 * pulse(t, 0.31 + (ex < 500) * 0.012, 0.050) + 0.43 * pulse(
            t, 2.48, 0.075
        )
        weight = smooth(1 - ((X - ex) / rx) ** 2)
        top = ey - ry
        floor = ey + ry
        center = floor - (floor - top) * (1 - strength * weight)
        between = (Y >= center) & (Y <= floor)
        mapped = np.where(
            between,
            top + (Y - center) * (floor - top) / np.maximum(2, floor - center),
            Y,
        )
        above = (Y < center) & (Y > top - 10)
        mapped = np.where(
            above,
            top - 10 + (Y - (top - 10)) * 10 / np.maximum(1, center - (top - 10)),
            mapped,
        )
        srcy += mapped - Y
    local = np.exp(-(((X - 500) / 148) ** 4) - ((Y - 213) / 177) ** 4)
    nod = (2.2 * pulse(t, 1.14, 0.2) + 3.1 * smooth((t - 2.1) / 0.7)) * local
    lookshift = 2.5 * smooth((t - 2.1) / 0.6) * local
    ch = [
        map_coordinates(
            photo[:, :, c], [srcy - nod, X - lookshift], order=1, mode="nearest"
        )
        for c in range(3)
    ]
    fr = Image.fromarray(
        np.stack(ch, axis=2)
    )  # Static tight frame excludes the prior cake and presenting gauntlet.
    fr = fr.crop((160, 38, 680, 331)).resize((704, 396), Image.Resampling.LANCZOS)
    if i in [0, 10, 23, 35, 53, 66, 92]:
        fr.save(assets / f"face-check-{i:02}.jpg", quality=91)
    encoder.stdin.write(fr.tobytes())
encoder.stdin.close()
assert encoder.wait() == 0
(assets / "face-provenance.json").write_text(
    json.dumps(
        {
            "shot": "P21 fictional ADR after contact",
            "duration": 3,
            "fps": fps,
            "source_files": {
                f: sha(inputs / f) for f in ["face-clean.png", "face-frosting.png"]
            },
            "provenance": "Wan P21 impact approach and contact, press-f01 and press-f06 from prior P21 output; local masked resampling of cake texture, articulated jaw, asymmetric eyelids and settle. No new provider.",
            "output_sha256": sha(dest),
        },
        indent=2,
    )
)
