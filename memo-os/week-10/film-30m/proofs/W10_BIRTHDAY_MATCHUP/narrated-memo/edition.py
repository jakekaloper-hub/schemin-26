"""Set the three narrated pages as a cinematic, typeset Week 10 spread."""

from bisect import bisect_right
from functools import lru_cache
from pathlib import Path
import argparse
import json
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

ROOT = Path(__file__).resolve().parent
W, H, FPS = 1280, 720, 24
PANEL = (508, 100)
PW, PH = 746, 560
GOLD = "#dbb16c"
CREAM = "#faf3df"
QUIET = "#c2b7a7"
PALE = "#e8d0a4"
GROUPS = {
    19: ((0, 1), (2,), (3, 4)),
    20: ((0,), (1, 2), (3, 4)),
    21: ((0, 1), (2,), (3, 4)),
}
TITLES = {
    19: ("A Very", "Generous Guest"),
    20: ("The 200 Burger",),
    21: ("Many Unhappy", "Returns"),
}


@lru_cache(maxsize=64)
def font(family, size):
    path = subprocess.check_output(["fc-match", "-f", "%{file}", family], text=True)
    return ImageFont.truetype(path, size)


SERIF = "P052:style=Bold"
ITALIC = "P052:style=Italic"
SANS = "Open Sans"
COND = "DejaVu Sans:style=Condensed Bold"


def tracked(d, xy, text, f, fill, spacing=2):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill, anchor="la")
        x += f.getlength(ch) + spacing


def lines(text, f, max_width):
    result = []
    for word in text.split():
        if not result or f.getlength(result[-1] + " " + word) > max_width:
            result.append(word)
        else:
            result[-1] += " " + word
    return result


def outline_card(d, box, color):
    x, y, r, b = box
    d.line(
        [
            (x, y + 8),
            (x + 8, y),
            (r - 8, y),
            (r, y + 8),
            (r, b - 8),
            (r - 8, b),
            (x + 8, b),
            (x, b - 8),
            (x, y + 8),
        ],
        fill=color,
        width=1,
    )


def underprint():
    room = Image.open(ROOT / "design/ceiling.jpg").convert("RGB")
    im = ImageOps.fit(room, (W, H), method=Image.Resampling.LANCZOS).filter(
        ImageFilter.GaussianBlur(9)
    )
    a = np.array(im, dtype=float)
    y, x = np.indices((H, W))
    light = 0.05 + 0.11 * np.exp(-(((x - 250) / 300) ** 2) - ((y - 530) / 330) ** 2)
    noise = np.random.default_rng(192021).normal(0, 1.25, (H, W))
    paper = np.clip(
        a * light[:, :, None] + np.array([16, 13, 13]) + noise[:, :, None], 0, 255
    ).astype("uint8")
    out = Image.fromarray(paper)
    d = ImageDraw.Draw(out)
    tracked(d, (38, 18), "SCHEMIN ’26", font(COND, 37), CREAM, 3.1)
    start = 38 + sum(font(COND, 37).getlength(c) + 3.1 for c in "SCHEMIN ’26")
    d.ellipse((start + 12, 39, start + 17, 44), fill=GOLD)
    tracked(d, (start + 36, 22), "WEEK 10", font(COND, 31), CREAM, 2.8)
    d.text(
        (1248, 27),
        "Dr. Duckhook vs His Majesty’s Blood",
        font=font(ITALIC, 30),
        fill=CREAM,
        anchor="ra",
    )
    d.line((31, 77, 1249, 77), fill=GOLD, width=2)
    d.line((31, 81, 1249, 81), fill="#68523c")
    d.rectangle(
        (PANEL[0] - 2, PANEL[1] - 2, PANEL[0] + PW + 1, PANEL[1] + PH + 1),
        outline="#987547",
        width=1,
    )
    return out


class Edition:
    def __init__(self):
        self.cues = json.loads((ROOT / "cues.json").read_text())
        self.chapters = json.loads((ROOT / "chapter-times.json").read_text())
        self.copy = json.loads((ROOT / "copy.json").read_text())
        self.base = underprint()
        self.indices = {}
        for i, c in enumerate(self.cues):
            same = [
                p
                for p in self.cues[:i]
                if p["folio"] == c["folio"] and p["kind"] == c["kind"]
            ]
            self.indices[i] = len(same)
        self.body = {
            f: [c["text"] for c in self.cues if c["folio"] == f and c["kind"] == "body"]
            for f in TITLES
        }
        self.pages = {}
        for f in TITLES:
            self.pages[f] = Image.open(ROOT / f"design/folio-{f}.jpg").convert("RGB")
        self.triptych = self.printed_pages()
        self.insets = {
            f: ImageOps.fit(Image.open(ROOT / f"design/inset-{f}.jpg"), (PW, 185))
            for f in TITLES
        }
        self.page_cache = {}

    def printed_pages(self):
        bg = ImageOps.fit(Image.open(ROOT / "design/ceiling.jpg"), (PW, PH)).filter(
            ImageFilter.GaussianBlur(12)
        )
        bg = Image.blend(Image.new("RGB", bg.size, "#231c16"), bg.convert("RGB"), 0.21)
        for i, f in enumerate(TITLES):
            page = self.pages[f].copy()
            page.thumbnail((229, 437), Image.Resampling.LANCZOS)
            x = 17 + i * 243
            y = (PH - page.height) // 2
            shadow = Image.new("RGBA", (PW, PH))
            ImageDraw.Draw(shadow).rectangle(
                (x + 3, y + 5, x + page.width + 4, y + page.height + 8),
                fill=(0, 0, 0, 230),
            )
            bg = Image.alpha_composite(
                bg.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(7))
            ).convert("RGB")
            bg.paste(page, (x, y))
            ImageDraw.Draw(bg).rectangle(
                (x - 1, y - 1, x + page.width, y + page.height),
                outline="#b99560",
                width=1,
            )
        return bg

    def plate(self, f, kind, idx):
        key = f, kind, idx
        if key in self.page_cache:
            return self.page_cache[key]
        im = self.base.copy()
        d = ImageDraw.Draw(im)
        # Folio number and hairline mirror the running foot of the print edition.
        d.line((37, 689, 606, 689), fill="#947448", width=1)
        d.line((674, 689, 1244, 689), fill="#947448", width=1)
        d.text((640, 671), str(f), font=font(ITALIC, 29), fill=CREAM, anchor="ma")
        if kind in ("result", "stat"):
            self.score(d, idx if kind == "stat" else -1)
        else:
            for j, s in enumerate(TITLES[f]):
                d.text(
                    (36, 119 + 55 * j), s, font=font(SERIF, 51), fill=PALE, anchor="la"
                )
            rule = 264 if len(TITLES[f]) > 1 else 210
            d.line((39, rule, 117, rule), fill=GOLD, width=2)
            d.polygon(
                [(124, rule - 3), (127, rule), (124, rule + 3), (121, rule)], fill=GOLD
            )
            active = idx if kind == "body" else 0
            group = next(g for g in GROUPS[f] if active in g)
            for size in (27, 26, 25, 24, 23):
                body_font = font(SANS, size)
                paras = [lines(self.body[f][j], body_font, 426) for j in group]
                space = size + 9
                if sum(len(p) * space + 18 for p in paras) <= 336:
                    break
            y = rule + 29
            for j, p in zip(group, paras):
                live = kind == "body" and j == active
                if live:
                    d.line((37, y + 6, 37, y + space * len(p) - 6), fill=GOLD, width=2)
                for line in p:
                    d.text(
                        (49, y),
                        line.replace("'", "’"),
                        font=body_font,
                        fill=CREAM if live else QUIET,
                        anchor="la",
                    )
                    y += space
                y += 18
        self.page_cache[key] = im
        return im

    def score(self, d, stat_index):
        r = self.copy["21"]["result"]
        d.text((37, 115), "Week 10 Final", font=font(SERIF, 45), fill=PALE)
        outline_card(d, (35, 191, 476, 414), GOLD)
        d.line((48, 273, 463, 273), fill="#73634e")
        for j, (team, points, record) in enumerate(
            (
                (r["winner"], r["winner_points"], r["winner_record"]),
                (r["loser"], r["loser_points"], r["loser_record"]),
            )
        ):
            y = 204 + 86 * j
            d.text((53, y), team.replace("'", "’"), font=font(SERIF, 25), fill=CREAM)
            d.text((454, y - 4), points, font=font(SERIF, 35), fill=CREAM, anchor="ra")
            d.text((53, y + 37), f"Record  {record}", font=font(SANS, 18), fill=QUIET)
        d.line((48, 361, 463, 361), fill="#73634e")
        d.text((53, 369), "Margin", font=font(ITALIC, 24), fill=PALE)
        d.text((454, 369), r["margin"], font=font(SERIF, 26), fill=PALE, anchor="ra")
        for j, entry in enumerate(self.copy["21"]["football_context"].split(";")):
            name, val = entry.strip().rstrip(".").rsplit(" ", 1)
            y = 445 + 46 * j
            if stat_index == j:
                d.line((37, y + 4, 37, y + 30), fill=GOLD, width=2)
            d.text(
                (50, y),
                name,
                font=font(SANS, 23),
                fill=CREAM if stat_index == j else QUIET,
            )
            d.text(
                (461, y),
                val,
                font=font(SERIF, 25),
                fill=CREAM if stat_index == j else PALE,
                anchor="ra",
            )

    def layout(self, image, folio, kind, idx):
        out = self.plate(folio, kind, idx).copy()
        panel = (
            self.triptych.copy()
            if kind == "stat"
            else ImageOps.fit(
                image.convert("RGB"), (PW, PH), method=Image.Resampling.LANCZOS
            )
        )
        if kind == "intro" or (kind == "title" and folio != 21):
            # The diagonal boundary reprises the two illustrated panels on folios 19 and 20.
            mask = Image.new("L", (PW, PH))
            md = ImageDraw.Draw(mask)
            edge = ((0, 505), (PW, 407))
            md.polygon([*edge, (PW, PH), (0, PH)], fill=255)
            strip = Image.new("RGB", (PW, PH))
            strip.paste(self.insets[folio], (0, PH - 185))
            panel.paste(strip, (0, 0), mask)
            ImageDraw.Draw(panel).line(edge, fill=GOLD, width=3)
        out.paste(panel, PANEL)
        return out

    def cue_at(self, n):
        page = next(c for c in self.chapters if c["start_frame"] <= n < c["end_frame"])
        indices = [i for i, c in enumerate(self.cues) if c["folio"] == page["folio"]]
        ix = max(
            0,
            bisect_right([round(self.cues[i]["start"] * FPS) for i in indices], n) - 1,
        )
        i = indices[ix]
        c = self.cues[i]
        return c, self.indices[i], page

    def frame(self, n, v):
        c, idx, page = self.cue_at(n)
        f, kind = c["folio"], c["kind"]
        elapsed = max(0, n / FPS - c["start"])
        duration = c["end"] - c["start"]
        # The compositor carries the final pose across a sentence's brief reading pause.
        image = (
            self.triptych
            if kind == "stat"
            else v.frame(
                f,
                kind,
                idx,
                min(1, elapsed / duration),
                elapsed=min(elapsed, duration),
                duration=duration,
            )
        )
        return self.layout(image, f, kind, idx)


def stamp(t):
    m = round(t * 1000)
    return (
        f"{m // 3600000:02d}:{m // 60000 % 60:02d}:{m // 1000 % 60:02d},{m % 1000:03d}"
    )


def render(output, audio):
    from visuals import Visuals

    ed = Edition()
    v = Visuals(ROOT / "picture")
    subtitle = ROOT / "memo.srt"
    blocks = []
    for n, c in enumerate(ed.cues, 1):
        caption = "\n".join(lines(c["text"], font(SANS, 24), 720))
        blocks.append(f"{n}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{caption}\n")
    subtitle.write_text("\n".join(blocks))
    chapters = ROOT / "memo.ffmetadata"
    chapters.write_text(
        ";FFMETADATA1\n"
        + "".join(
            f"[CHAPTER]\nTIMEBASE=1/24\nSTART={c['start_frame']}\nEND={c['end_frame']}\ntitle={c['folio']} · {ed.copy[str(c['folio'])]['headline']}\n"
            for c in ed.chapters
        )
    )
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-v",
        "error",
        "-nostdin",
        "-y",
        "-f",
        "rawvideo",
        "-s",
        "1280x720",
        "-pix_fmt",
        "rgb24",
        "-r",
        "24",
        "-i",
        "-",
        "-i",
        str(audio),
        "-i",
        str(subtitle),
        "-i",
        str(chapters),
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-map",
        "2:s",
        "-map_chapters",
        "3",
        "-metadata",
        "title=Schemin ’26 • The 200 Burger | Narrated Week 10 memo",
        "-metadata",
        "comment=" + (ROOT / "audio-src/SOUND-CREDITS.txt").read_text(),
        "-metadata:s:s:0",
        "language=eng",
        "-disposition:s:0",
        "0",
        "-metadata:s:s:0",
        "handler_name=Week 10 manuscript",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "18",
        "-threads",
        "3",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,setsar=1",
        "-color_primaries",
        "bt709",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        "-c:s",
        "mov_text",
        "-movflags",
        "+faststart",
        str(output),
    ]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for n in range(ed.chapters[-1]["end_frame"]):
            enc.stdin.write(ed.frame(n, v).tobytes())
    finally:
        enc.stdin.close()
        v.close()
    if enc.wait():
        raise RuntimeError("Narrated edition encode failed")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, default=ROOT / "Narrated-Matchup.mp4")
    ap.add_argument("--audio", type=Path, default=ROOT / "audio.wav")
    args = ap.parse_args()
    render(args.output, args.audio)
