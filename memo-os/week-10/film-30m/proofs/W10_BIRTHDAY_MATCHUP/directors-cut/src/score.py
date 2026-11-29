"""Render the final place setting and the two actual team scores."""

from pathlib import Path
import subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "inputs"
WIDTH, HEIGHT, FPS = 1280, 720, 32
ART_WIDTH = 852
PAPER = (27, 40, 36)
INK = (248, 239, 211)
GOLD = (223, 183, 113)
MUTED = (185, 195, 175)


def font(name, size):
    path = subprocess.check_output(["fc-match", "-f", "%{file}", name], text=True)
    return ImageFont.truetype(path, size)


def ledger():
    width = WIDTH - ART_WIDTH
    y, x = np.indices((HEIGHT, width))
    rng = np.random.default_rng(20876)
    shade = 3 * (1 - y / HEIGHT) - 4 * (x / width) + rng.normal(0, 0.8, (HEIGHT, width))
    background = np.clip(np.asarray(PAPER) + shade[:, :, None], 0, 255).astype("uint8")
    copy = Image.new("RGBA", (width, HEIGHT))
    d = ImageDraw.Draw(copy)
    left, right = 35, width - 35

    def write(x, y, words, face, size, color=INK, anchor="la"):
        d.text((x, y), words, font=font(face, size), fill=color, anchor=anchor)

    def rule(y):
        d.line((left, y, right, y), fill=(137, 130, 99), width=1)

    write(left, 38, "PRO SCHEMIN’   /   WEEK 10", "DejaVu Sans:style=Bold", 17, GOLD)
    write(left, 73, "Jackson Country Club", "P052:style=Italic", 27)
    rule(136)
    write(left, 165, "His Majesty’s Blood", "P052", 31)
    write(left - 2, 202, "208.76", "P052:style=Bold", 83)
    write(left + 1, 303, "RECORD   6–4", "DejaVu Sans", 17, MUTED)
    rule(358)
    write(left, 387, "Dr. Duckhook", "P052", 31)
    write(left - 2, 425, "127.67", "P052", 83)
    write(left + 1, 526, "RECORD   6–4", "DejaVu Sans", 17, MUTED)
    rule(605)
    write(left, 634, "FINAL", "DejaVu Sans:style=Bold", 18, GOLD)
    write(right, 632, "Margin   81.09", "P052", 24, INK, "ra")
    return background, np.asarray(copy)


def make_plate():
    img = cv2.imread(str(INPUT / "endplate.png"))
    # The outer panel is a crop of an editorial folio. Reconstruct the cloth
    # only under its overprinted white text, leaving the gloves and food intact.
    y, x = np.indices(img.shape[:2])
    neutral = img.max(2) - img.min(2)
    mask = ((x < 146) & (y < 321) & (img.min(2) > 80) & (neutral < 65)).astype(
        "uint8"
    ) * 255
    mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    return cv2.inpaint(img, mask, 6, cv2.INPAINT_TELEA)


def main():
    directory = ROOT / "assets"
    directory.mkdir(exist_ok=True)
    source = cv2.VideoCapture(str(INPUT / "ending-motion.mp4"))
    if not source.isOpened():
        raise RuntimeError("Cannot open ending motion")
    plate = make_plate()
    base, copy = ledger()
    rgb = copy[:, :, :3].astype("float32")
    alpha = copy[:, :, 3:4].astype("float32") / 255
    h, w = 477, 848
    y = np.arange(h)[:, None]
    feather = np.clip(np.minimum(y, h - 1 - y) / 12, 0, 1).astype("float32")[:, :, None]
    encoder = subprocess.Popen(
        [
            "ffmpeg",
            "-nostdin",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "1280x720",
            "-r",
            str(FPS),
            "-i",
            "-",
            "-vf",
            "scale=out_color_matrix=bt709:out_range=tv,setsar=1",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-colorspace",
            "bt709",
            "-c:v",
            "libx264",
            "-threads",
            "2",
            "-crf",
            "16",
            "-pix_fmt",
            "yuv420p",
            str(directory / "score.mp4"),
        ],
        stdin=subprocess.PIPE,
    )
    previous = -1
    try:
        for n in range(6 * FPS):
            index = n * 24 // FPS
            if index != previous:
                ok, motion = source.read()
                if not ok:
                    raise RuntimeError("Ending motion ended early")
                previous = index
            scene = plate.copy()
            roi = scene[135:612]
            active = cv2.resize(motion, (w, h), interpolation=cv2.INTER_CUBIC)
            roi[:] = active * feather + roi * (1 - feather)
            # Preserve aspect ratio on an edge-to-edge portrait crop of the spread.
            crop_height = 600
            crop_width = round(ART_WIDTH * crop_height / HEIGHT)
            framed = scene[80 : 80 + crop_height, 74 : 74 + crop_width]
            left = cv2.cvtColor(
                cv2.resize(framed, (ART_WIDTH, HEIGHT), interpolation=cv2.INTER_CUBIC),
                cv2.COLOR_BGR2RGB,
            )
            t = min(1, n / 17)
            ease = t * t * (3 - 2 * t)
            a = alpha * ease
            panel = (base * (1 - a) + rgb * a).astype("uint8")
            panel[:, 0:2] = GOLD
            encoder.stdin.write(np.concatenate((left, panel), axis=1).tobytes())
    finally:
        source.release()
        encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError("Score encode failed")


if __name__ == "__main__":
    main()
