"""Five-second P19 handoff + ribbon release. Rebuild with Python, Pillow, NumPy, SciPy and FFmpeg."""

from pathlib import Path
import subprocess
import tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates

ROOT = Path(__file__).resolve().parents[1]
INPUT, OUTPUT = ROOT / "inputs", ROOT / "assets"
WIDTH, HEIGHT = 704, 396


def ease(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def knot_tex(reference):
    crop = reference.crop((178, 179, 379, 259)).convert("RGBA")
    polygon = [
        (7, 53),
        (12, 43),
        (13, 30),
        (9, 17),
        (14, 13),
        (22, 8),
        (33, 4),
        (39, 4),
        (52, 7),
        (61, 6),
        (65, 9),
        (68, 40),
        (76, 29),
        (86, 13),
        (99, 2),
        (106, 0),
        (121, 4),
        (139, 7),
        (146, 12),
        (150, 17),
        (150, 25),
        (164, 26),
        (174, 29),
        (185, 45),
        (193, 59),
        (191, 66),
        (186, 70),
        (162, 70),
        (143, 65),
        (116, 70),
        (107, 72),
        (84, 73),
        (79, 68),
        (70, 65),
        (68, 69),
        (60, 68),
        (57, 61),
        (52, 69),
        (43, 68),
        (33, 66),
        (22, 68),
        (9, 68),
        (8, 64),
        (29, 60),
        (9, 61),
    ]
    mask = Image.new("L", crop.size)
    ImageDraw.Draw(mask).polygon(polygon, fill=255)
    crop.putalpha(mask.filter(ImageFilter.GaussianBlur(0.55)))
    return crop


def add_tail(target, points, width, seed, texture):
    """Project the photographed gold weave onto an unthreading strip."""
    points = np.asarray(points)
    lengths = np.r_[
        0, np.cumsum(np.maximum(0.5, np.linalg.norm(np.diff(points, axis=0), axis=1)))
    ]
    coord = np.linspace(0, lengths[-1], max(4, int(lengths[-1] * 1.4)))
    p = np.column_stack(
        [PchipInterpolator(lengths, points[:, a])(coord) for a in range(2)]
    )
    ang = np.gradient(p, axis=0)
    ang /= np.maximum(np.linalg.norm(ang, axis=1)[:, None], 1e-6)
    norm = np.column_stack((-ang[:, 1], ang[:, 0]))
    draw = ImageDraw.Draw(target)
    for i in range(len(p) - 1):
        u = i / (len(p) - 1)
        twist = 0.62 + 0.35 * np.sin(np.pi * (u * 1.24 + 0.02)) ** 2
        twidth = width * twist
        for j in range(5):
            a = (j / 5 - 0.5) * twidth
            b = ((j + 1) / 5 - 0.5) * twidth
            quad = [
                p[i] + norm[i] * a,
                p[i + 1] + norm[i + 1] * a,
                p[i + 1] + norm[i + 1] * b,
                p[i] + norm[i] * b,
            ]
            col = texture[
                (int(7 + 2.5 * np.cos(u * 5 + seed) + j * 1.5)) % texture.shape[0],
                (int(i * 0.59 + seed)) % texture.shape[1],
            ]
            lum = 0.78 + 0.16 * np.sin(u * 9 + ang[i, 1]) + 0.22 * (j in (0, 4))
            draw.polygon(
                [tuple(x) for x in quad],
                fill=tuple(np.clip(col * lum, 0, 255).astype("uint8")) + (255,),
            )


def shifted_glove(source, time):
    """The same photographed glove follows the right ribbon tail and returns to the locked grip."""
    pull = ease((time - 0.16) / 0.94)
    settle = ease((time - 1.25) / 0.57)
    dx = 15 * pull * (1 - settle)
    dy = 8 * pull * (1 - settle)
    y, x = np.indices((HEIGHT, WIDTH), dtype=np.float32)
    weight = np.exp(-0.5 * (((x - 452) / 52) ** 2 + ((y - 333) / 43) ** 2))
    full = np.asarray(source)
    if dx == 0 and dy == 0:
        return source, x, y
    remap = [y - dy * weight, x - dx * weight]
    a = np.stack(
        [
            map_coordinates(full[:, :, i], remap, order=1, mode="nearest")
            for i in range(3)
        ],
        axis=-1,
    )
    return Image.fromarray(a), remap[1], remap[0]


def clip(source, full, reference, raw):
    bow = knot_tex(reference)
    # Source glove pixels must always cover the silk.
    glove = Image.new("L", source.size)
    g = ImageDraw.Draw(glove)
    g.polygon(
        [
            (181, 290),
            (183, 257),
            (190, 238),
            (199, 221),
            (214, 216),
            (232, 213),
            (250, 214),
            (267, 222),
            (275, 240),
            (273, 250),
            (258, 261),
            (248, 276),
            (230, 279),
            (217, 286),
            (200, 292),
            (190, 294),
        ],
        fill=255,
    )
    g.polygon(
        [
            (419, 314),
            (428, 304),
            (450, 296),
            (473, 292),
            (511, 293),
            (531, 307),
            (544, 321),
            (538, 351),
            (516, 375),
            (483, 396),
            (433, 396),
            (429, 386),
            (426, 373),
            (421, 364),
            (423, 352),
            (417, 345),
            (419, 334),
            (425, 327),
        ],
        fill=255,
    )
    glove = np.asarray(glove.filter(ImageFilter.GaussianBlur(0.7)))
    texture = (
        np.asarray(reference.crop((298, 282, 318, 353)).convert("RGB"))
        .astype(float)
        .transpose(1, 0, 2)
    )
    for frame in range(64):
        t = frame / 32
        if t >= 1.85:
            raw.write(full.tobytes())
            continue
        actor, x, y = shifted_glove(source, t)
        contraction = ease((t - 0.21) / 0.98)
        withdraw = ease((t - 0.78) / 0.96)
        drop = ease((t - 1.27) / 0.52)
        k = np.array(
            [
                227 + 12 * contraction + 223 * withdraw,
                289 + 4 * contraction + 44 * withdraw + 117 * drop,
            ]
        )
        far = np.array(
            [47 + 190 * withdraw + 221 * drop, 310 + 14 * withdraw + 115 * drop]
        )
        near = np.array(
            [443 + 19 * contraction + 14 * drop, 330 + 9 * contraction + 117 * drop]
        )
        art = Image.new("RGBA", source.size)
        add_tail(
            art,
            [far, far * 0.6 + k * 0.4 + (0, -2), far * 0.3 + k * 0.7 + (0, 1), k],
            11,
            7,
            texture,
        )
        add_tail(
            art,
            [
                k,
                k * 0.68 + near * 0.32 + (0, -4),
                k * 0.28 + near * 0.72 + (0, -2),
                near,
            ],
            11,
            24,
            texture,
        )
        # Transform two halves separately around the same knot, so the bights empty toward the tugging hand.
        for left in (True, False):
            z = 1 - ease((t - (0.20 if left else 0.34)) / (0.64 if left else 0.69))
            if z < 0.012:
                continue
            piece = bow.crop((0, 0, 64, 75) if left else (62, 0, 195, 75))
            sx = 0.64 * z
            sy = 0.63 * (z**0.65)
            fitted = piece.resize(
                (max(1, round(piece.width * sx)), max(1, round(piece.height * sy))),
                Image.Resampling.LANCZOS,
            )
            anchor = (
                round(k[0] - piece.width * sx) if left else round(k[0] - 2 * sx),
                round(k[1] - 54 * sy),
            )
            art.alpha_composite(fitted, anchor)
        front = np.asarray(map_coordinates(glove, [y, x], order=1, mode="nearest"))
        shadow = Image.new("RGBA", source.size)
        shade = Image.new("L", source.size)
        shade.paste(art.getchannel("A").filter(ImageFilter.GaussianBlur(2.1)), (1, 3))
        shadow.putalpha(shade.point(lambda v: int(v * 0.47)))
        comp = actor.convert("RGBA")
        comp.alpha_composite(shadow)
        comp.alpha_composite(art)
        comp = Image.composite(actor, comp.convert("RGB"), Image.fromarray(front))
        # Restore full native source detail as the hands settle into the next generated shot.
        comp = comp.resize(full.size, Image.Resampling.LANCZOS)
        if t > 1.72:
            comp = Image.blend(comp, full, float(ease((t - 1.72) / 0.13)))
        raw.write(comp.tobytes())


def ff(*args):
    subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-threads",
            "2",
            "-filter_threads",
            "2",
            "-y",
            *map(str, args),
        ],
        check=True,
    )


def render():
    OUTPUT.mkdir(exist_ok=True)
    full = Image.open(INPUT / "reveal-first-full.png").convert("RGB")
    source = full.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    reference = Image.open(INPUT / "bow-reference.png").convert("RGB")
    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        insert = temp / "release.mp4"
        enc = subprocess.Popen(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-s",
                "1280x720",
                "-r",
                "32",
                "-i",
                "-",
                "-an",
                "-vf",
                "scale=out_color_matrix=bt709:out_range=tv",
                "-c:v",
                "libx264",
                "-threads",
                "2",
                "-crf",
                "15",
                "-pix_fmt",
                "yuv420p",
                "-colorspace",
                "bt709",
                "-color_trc",
                "bt709",
                "-color_primaries",
                "bt709",
                str(insert),
            ],
            stdin=subprocess.PIPE,
        )
        clip(source, full, reference, enc.stdin)
        enc.stdin.close()
        if enc.wait() != 0:
            raise RuntimeError("ribbon encode failed")
        ff(
            "-i",
            INPUT / "gift-handoff.mp4",
            "-i",
            insert,
            "-filter_complex_threads",
            "2",
            "-filter_complex",
            "[0:v]setpts=(PTS-STARTPTS)*3/5,fps=32,trim=end_frame=96,setpts=PTS-STARTPTS[a];[1:v]trim=end_frame=64,setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0,fps=32,settb=1/32,setpts=N[v]",
            "-map",
            "[v]",
            "-r",
            "32",
            "-fps_mode",
            "cfr",
            "-frames:v",
            160,
            "-an",
            "-threads",
            "2",
            "-c:v",
            "libx264",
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
            "-movflags",
            "+faststart",
            OUTPUT / "gift.mp4",
        )


if __name__ == "__main__":
    render()
