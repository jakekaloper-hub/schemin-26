"""Render a four-second cake pickup from the Jackson sideboard and HMB's armor.

Run from the project root with Python 3, Pillow, NumPy, SciPy and FFmpeg:
    python src/cake.py
The controlling geometry uses native source pixels. The stage crop is fixed.
"""

from pathlib import Path
import hashlib
import json
import math
import subprocess

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "inputs"
OUT = ROOT / "assets" / "cake.mp4"
VIEW = (158, 55, 574, 289)
FPS = 32
W, H = 576, 324
Y, X = np.indices((H, W), dtype=float)
CAKE_FOOT = np.array([439.0, 255.0])


def polygon(size, points):
    m = Image.new("L", tuple(v * 3 for v in size))
    d = ImageDraw.Draw(m)
    d.polygon([(round(3 * x), round(3 * y)) for x, y in points], fill=255)
    return m.resize(size, Image.Resampling.LANCZOS)


def smooth(x):
    x = float(np.clip(x, 0, 1))
    return x * x * (3 - 2 * x)


def rotate(degrees, scale=1.0):
    a = math.radians(degrees)
    return scale * np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])


def transform(layer, source_anchor, world_anchor, matrix, size=(W, H)):
    inv = np.linalg.inv(matrix)
    shift = source_anchor - inv @ world_anchor
    params = (inv[0, 0], inv[0, 1], shift[0], inv[1, 0], inv[1, 1], shift[1])
    return layer.transform(
        size, Image.Transform.AFFINE, params, Image.Resampling.BICUBIC
    )


def layer(image, alpha):
    a = image.convert("RGBA")
    a.putalpha(alpha)
    return a


def rgb(arr):
    return Image.fromarray(np.clip(arr, 0, 255).astype("uint8"), "RGB")


def soft_overlay(im, color, alpha):
    return im * (1 - alpha[:, :, None]) + color * alpha[:, :, None]


stage = Image.open(INPUT / "cake-sideboard.png").convert("RGB")
plate = np.asarray(stage).astype(float)
# Exact scalloped silhouette of the official P20 frosting and thin cake board.
old = [
    (454, 95),
    (455, 89),
    (461, 88),
    (460, 72),
    (456, 68),
    (458, 56),
    (459, 41),
    (459, 33),
    (462, 25),
    (467, 20),
    (472, 16),
    (480, 16),
    (484, 13),
    (492, 15),
    (500, 12),
    (506, 13),
    (511, 10),
    (518, 11),
    (523, 10),
    (531, 13),
    (536, 10),
    (543, 11),
    (549, 9),
    (556, 12),
    (562, 10),
    (568, 11),
    (574, 12),
    (582, 11),
    (590, 10),
    (596, 12),
    (603, 10),
    (609, 12),
    (616, 12),
    (622, 15),
    (627, 13),
    (634, 14),
    (640, 16),
    (645, 18),
    (649, 20),
    (655, 27),
    (656, 36),
    (656, 52),
    (660, 64),
    (657, 72),
    (658, 88),
    (663, 90),
    (665, 99),
    (659, 101),
    (542, 101),
    (456, 100),
]
sil = polygon((W, H), [(x - 116, y + 155) for x, y in old])
cake = layer(stage, sil)
# Replace only pixels hidden behind the cake. Carry actual panel grain and
# vertical lines downward from the neighboring wall, feathering at the outline.
mask = np.asarray(sil) > 2
wide = ndimage.binary_dilation(mask, iterations=3)
weight = ndimage.gaussian_filter(wide.astype(float), 1.0)
sample_y = Y - 108 - 1.6 * np.sin(X / 35)
repair = np.stack(
    [
        ndimage.map_coordinates(plate[:, :, j], [sample_y, X], order=1, mode="nearest")
        for j in range(3)
    ],
    axis=-1,
)
# Remove residual highlight from candles by retaining the naturally dark wall exposure.
repair = np.clip(repair * np.array([0.94, 0.92, 0.89]), 0, 255)
base = soft_overlay(plate, repair, weight)
# Exposed top of the gold stand. Its original front rim and pedestal are retained.
a, b = 120.0, 8.1
cx, cy = 444.0, 253.0
ellipse = ((X - cx) / a) ** 2 + ((Y - cy) / b) ** 2
dish_alpha = np.clip((1 - ellipse) * 8, 0, 1) * np.clip((256 - Y) * 1.75, 0, 1)
hlight = (
    0.12
    + 0.24 * np.exp(-(((Y - 251.6) / 1.65) ** 2))
    + 0.17 * (np.sin((X - 300) / 18) ** 6)
    + 0.13 * np.sin(X / 13 + Y * 0.09)
)
hlight += (
    0.21 * np.exp(-(((ellipse - 0.8) / 0.18) ** 2))
    + 0.08 * np.sin(ellipse * 78) ** 2
    + 0.13 * np.sin(X / 8 + Y / 3) ** 8
)
dish_color = np.array([96.0, 54.0, 18.0]) + hlight[:, :, None] * np.array(
    [132.0, 102.0, 63.0]
)
base = soft_overlay(base, dish_color, dish_alpha)
# Natural soft contact shadow falls only on the stand and dissipates as the prop rises.
contact = np.exp(-(((X - 439) / 102) ** 4) - ((Y - 253.0) / 6.1) ** 2) * dish_alpha
# Source eyelets and armor are kept. The manual matte excludes the P19 gift
# between the thumb and curling fingers and preserves the forearm-to-cuff join.
actor = Image.open(INPUT / "cake-gauntlet-source.png").convert("RGB")
actor_edge = [
    (0, 288),
    (0, 217),
    (8, 181),
    (12, 136),
    (16, 110),
    (27, 79),
    (34, 56),
    (44, 37),
    (47, 25),
    (54, 0),
    (204, 0),
    (195, 8),
    (181, 17),
    (164, 26),
    (131, 34),
    (125, 45),
    (129, 58),
    (138, 68),
    (145, 80),
    (153, 93),
    (163, 106),
    (170, 106),
    (178, 107),
    (188, 110),
    (198, 113),
    (202, 115),
    (201, 119),
    (198, 121),
    (189, 119),
    (186, 118),
    (185, 124),
    (192, 132),
    (200, 137),
    (207, 138),
    (211, 138),
    (212, 141),
    (209, 144),
    (202, 148),
    (193, 150),
    (182, 150),
    (173, 147),
    (166, 144),
    (160, 145),
    (153, 150),
    (149, 159),
    (148, 172),
    (151, 184),
    (157, 197),
    (163, 212),
    (164, 224),
    (161, 241),
    (158, 261),
    (162, 288),
]
# Limit the body to its real silhouette left of the former box. A narrower
# cropped body prevents source-box fragments reappearing in the sideboard.
actor_alpha = polygon(actor.size, actor_edge)
ar = np.asarray(actor_alpha).copy()
# Remove a three-pixel green reflection from the original gift on the curved tip.
arm_pixels = np.asarray(actor).astype(float)
hand_patch = arm_pixels[131:144, 185:213]
rr, gg, bb = hand_patch.transpose(2, 0, 1)
green = np.clip((gg - rr + 5) / 15, 0, 1) * np.clip((gg - bb) / 13, 0, 1)
luma = hand_patch @ np.array([0.299, 0.587, 0.114])
warm = luma[:, :, None] * np.array([1.17, 0.97, 0.80])
hand_patch[:] = hand_patch * (1 - green[:, :, None]) + warm * green[:, :, None]
actor = rgb(arm_pixels)
# Map the source thumb and four curled fingertips into continuous support.
bearer = layer(actor, Image.fromarray(ar))
hand_gen = np.array([202.0, 140.0])
# Independent articulation uses the original costume texture and silhouette. The
# right palm's contact pixel stays in world space under the cake-board rim.
garment = np.asarray(bearer.crop((0, 0, 248, 288))).astype(np.float32)
garment[:, :, :3] *= garment[:, :, 3:4] / 255
gy, gx = np.indices(garment.shape[:2], dtype=np.float32)


def falloff(x, y, wx, wy):
    return np.exp(-0.5 * (((gx - x) / wx) ** 2 + ((gy - y) / wy) ** 2))


thumb_tip = falloff(198, 116, 11, 5.2)
curled_digits = falloff(199, 145, 12, 4.5)
arm_bend = falloff(126, 77, 32, 38)
cloak_weight = falloff(47, 171, 41, 91) * np.clip((gy - 21) / 114, 0, 1)
cloak_hem = falloff(48, 253, 50, 72) * np.clip((gy - 72) / 146, 0, 1)
pin = np.clip((np.hypot(gx - hand_gen[0], gy - hand_gen[1]) - 1.5) / 4.0, 0, 1)


def articulate(t):
    # The thumb closes on the near rim a little before the curled digits take
    # the load. A small release after the turn suggests a held weight.
    thumb = smooth((t - 1.30) / 0.31) - 0.16 * smooth((t - 2.68) / 0.57)
    fingers = smooth((t - 1.41) / 0.28) - 0.15 * smooth((t - 2.81) / 0.63)
    # Elbow gets ahead of the cloth on lift; the cape follows first along
    # the shoulder folds, then the heavier bottom edge.
    elbow = smooth((t - 1.54) / 0.56) - 0.47 * smooth((t - 2.49) / 0.64)
    elbow_counter = smooth((t - 2.76) / 0.52) - smooth((t - 3.54) / 0.39)
    cloth_lift = smooth((t - 1.75) / 0.59) - smooth((t - 2.13) / 0.79)
    hem_lift = smooth((t - 1.81) / 0.68) - smooth((t - 2.27) / 0.76)
    drag = smooth((t - 2.49) / 0.79) - smooth((t - 3.12) / 0.66)
    hem_drag = smooth((t - 2.65) / 0.87) - 0.70 * smooth((t - 3.47) / 0.65)
    dx = (
        -1.6 * thumb * thumb_tip
        - 1.0 * fingers * curled_digits
        - 3.1 * (elbow + elbow_counter) * arm_bend
        - 8.5 * drag * cloak_weight
        - 6.5 * hem_drag * cloak_hem
    ) * pin
    dy = (
        6.5 * thumb * thumb_tip
        - 2.5 * fingers * curled_digits
        - 4.7 * elbow * arm_bend
        + 2.3 * elbow_counter * arm_bend
        + 5.4 * cloth_lift * cloak_weight
        + 6.1 * hem_lift * cloak_hem
    ) * pin
    coords = [gy - dy, gx - dx]
    moved = np.stack(
        [
            ndimage.map_coordinates(
                garment[:, :, j], coords, order=1, mode="constant", cval=0
            )
            for j in range(4)
        ],
        axis=-1,
    )
    mask = moved[:, :, 3:4]
    moved[:, :, :3] = np.divide(
        255 * moved[:, :, :3],
        mask,
        out=np.zeros_like(moved[:, :, :3]),
        where=mask > 0.01,
    )
    return Image.fromarray(np.clip(moved, 0, 255).astype("uint8"), "RGBA")


# Thin champagne-card underside with an elliptical silhouette, warm near edge
# and soft radial falloff. The front frosting occludes its back half.
def underside(amount):
    art = Image.new("RGBA", (W, H))
    if amount <= 0:
        return art
    vertical = 3.8 + 6.1 * amount
    rel = ((X - 442) / 103.0) ** 2 + ((Y - 254.7) / vertical) ** 2
    alpha = np.clip((1 - rel) * 11, 0, 1)
    metal = (
        0.2
        + 0.38 * np.clip((Y - 249) / 15, 0, 1)
        + 0.15 * np.exp(-(((X - 390) / 44) ** 2))
        + 0.06 * np.cos(X * 0.18)
    )
    c = np.array([105, 69, 35]) + metal[:, :, None] * np.array([127, 104, 74])
    edge = np.exp(-(((rel - 0.90) / 0.09) ** 2)) * 0.65
    c = c * (1 - edge[:, :, None]) + np.array([226, 183, 129]) * edge[:, :, None]
    art = layer(rgb(c), Image.fromarray((alpha * 255).astype("uint8")))
    return art


def render(frame_number):
    t = frame_number / FPS
    reach = smooth((t - 0.12) / 1.24)
    grip = smooth((t - 1.33) / 0.39)
    rise = smooth((t - 1.72) / 1.02)
    turn = smooth((t - 2.37) / 1.18)
    carry = smooth((t - 3.0) / 0.96)
    # Hold an unambiguous weight-transfer interval before stand clearance.
    foot = CAKE_FOOT + [
        4.0 * rise + 43 * turn + 43 * carry,
        0.7 * grip - 29 * rise - 5 * turn - 2 * carry,
    ]
    cake_matrix = rotate(18 * turn + 8 * carry)
    clear = 0.5 * rise + 0.5 * turn
    bg = rgb(base * (1 - (0.26 * (1 - rise) * contact)[:, :, None])).convert("RGBA")
    # Essential physical contact is visible from a fixed camera throughout.
    bg.alpha_composite(transform(underside(clear), CAKE_FOOT, foot, cake_matrix))
    bg.alpha_composite(transform(cake, CAKE_FOOT, foot, cake_matrix))
    # Regulate palm position by the support point on the plate. Plate and palm
    # share a trajectory through the carry, with a small wrist rotation.
    palm_at = foot + cake_matrix @ np.array([-25.0, 3.0])
    palm_at += np.array([-244 * (1 - reach), 1.7 * (1 - grip) + 13 * (1 - reach)])
    wrist_angle = -6 + 7 * reach + 4 * grip + 15 * turn + 4 * carry
    m = rotate(wrist_angle, 1.57)
    bg.alpha_composite(transform(articulate(t), hand_gen, palm_at, m))
    return bg.crop(VIEW).resize((1280, 720), Image.Resampling.LANCZOS).convert("RGB")


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fps = str(FPS)
    process = subprocess.Popen(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pixel_format",
            "rgb24",
            "-video_size",
            "1280x720",
            "-framerate",
            fps,
            "-i",
            "-",
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "2",
            "-preset",
            "fast",
            "-crf",
            "16",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(OUT),
        ],
        stdin=subprocess.PIPE,
    )
    for i in range(4 * FPS):
        im = render(i)
        process.stdin.write(im.tobytes())
    process.stdin.close()
    if process.wait():
        raise RuntimeError("FFmpeg failed to encode the pickup")
    metadata = dict(
        duration_s=4,
        fps=FPS,
        frames=128,
        size=[1280, 720],
        sources=["inputs/cake-sideboard.png", "inputs/cake-gauntlet-source.png"],
        method="Practical plate/gauntlet segmentation, lower cake-board surface, reconstruction from set texture, stationary gold stand and contact shadows. Independently articulated thumb and curled fingers close around the rim, with a pinned support point, bending elbow and delayed cape folds during a screen-right carry.",
        sha256=hashlib.sha256(OUT.read_bytes()).hexdigest(),
    )
    OUT.with_suffix(".json").write_text(json.dumps(metadata, indent=2) + "\n")


if __name__ == "__main__":
    main()
