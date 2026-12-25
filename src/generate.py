#!/usr/bin/env python3
"""Generate the Iso Soda demo media from the pixel sprites."""
from __future__ import annotations

import math
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "examples" / "media"
OUT.mkdir(parents=True, exist_ok=True)

W, H, D = 22, 28, 10
S = 14
Wf, Hf = W * S, H * S
Ws, Hs = D * S, H * S
XF, YF = 70, 140
CW, CH = 600, 746

PAL = {
    "r": (232, 117, 136), "R": (196, 60, 86), "d": (142, 39, 64), "D": (88, 26, 44),
    "C": (244, 232, 214), "c": (205, 181, 161),
    "K": (28, 20, 32), "G": (36, 26, 43), "g": (62, 46, 74),
    "Y": (245, 192, 76), "O": (240, 138, 53), "B": (77, 155, 240), "b": (143, 214, 255),
    "P": (154, 111, 224), "p": (245, 138, 168), "N": (88, 189, 104), "n": (154, 229, 154),
    "M": (185, 178, 191), "m": (113, 106, 124), "S": (127, 224, 222), "W": (255, 247, 234),
}
OUTLINE = (23, 17, 26)
FLOOR_A = (193, 142, 92)
FLOOR_B = (176, 124, 77)
FLOOR_SEAM = (152, 101, 58)

GLYPH = {
    "S": ["111", "100", "111", "001", "111"],
    "O": ["111", "101", "101", "101", "111"],
    "D": ["110", "101", "101", "101", "110"],
    "A": ["010", "101", "111", "101", "101"],
}


def grid(w, h, fill):
    return [[fill] * w for _ in range(h)]


def rect(g, x0, y0, x1, y1, ch):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if 0 <= x < len(g[0]) and 0 <= y < len(g):
                g[y][x] = ch


def front_sprite():
    g = grid(W, H, "R")
    for y in range(H):
        g[y][0] = "r"
        g[y][W - 1] = "d"
    rect(g, 0, 0, W - 1, 0, "r")
    rect(g, 0, H - 1, W - 1, H - 1, "D")
    rect(g, 2, 2, 19, 8, "C")
    rect(g, 2, 8, 19, 8, "c")
    for i, ch in enumerate("SODA"):
        for ry, row in enumerate(GLYPH[ch]):
            for rx, v in enumerate(row):
                if v == "1":
                    g[3 + ry][4 + i * 4 + rx] = ["B", "O", "N", "P"][i]
    rect(g, 2, 10, 15, 18, "G")
    cans = [
        [("b", "B"), ("Y", "O"), ("p", "P"), ("b", "B")],
        [("Y", "O"), ("n", "N"), ("p", "P"), ("b", "B")],
        [("n", "N"), ("Y", "O"), ("b", "B"), ("p", "P")],
    ]
    for row_idx in range(3):
        top = 10 + row_idx * 3
        for cx, (lt, mn) in zip([3, 6, 9, 12], cans[row_idx]):
            g[top][cx] = lt
            g[top][cx + 1] = lt
            g[top + 1][cx] = lt
            g[top + 1][cx + 1] = mn
        rect(g, 2, top + 2, 15, top + 2, "g")
        g[top + 2][2] = "m"
        g[top + 2][15] = "m"
    for y, row in {
        10: "SSS", 11: "SSS", 13: "YNY", 14: "OOO",
        15: "MMM", 16: "MKM", 17: "MMM", 18: "mmm",
    }.items():
        for i, ch in enumerate(row):
            g[y][17 + i] = ch
    rect(g, 4, 20, 15, 21, "K")
    rect(g, 4, 22, 15, 22, "m")
    for y in (24, 25):
        for x in range(5, 17):
            g[y][x] = "d" if (x + y) % 2 == 0 else "R"
    rect(g, 0, 26, W - 1, 26, "R")
    return g


def side_sprite():
    g = grid(D, H, "d")
    for y in range(H):
        g[y][0] = "D"
        g[y][D - 1] = "R"
    rect(g, 0, 0, D - 1, 0, "r")
    rect(g, 0, H - 1, D - 1, H - 1, "D")
    rect(g, 2, 5, 7, 21, "D")
    rect(g, 3, 6, 7, 20, "d")
    rect(g, 3, 6, 7, 6, "r")
    for y in (9, 12, 15):
        rect(g, 3, y, 6, y, "D")
    return g


def top_sprite():
    g = grid(W, D, "r")
    rect(g, 2, 2, W - 3, D - 3, "R")
    rect(g, 3, 3, W - 4, 3, "r")
    rect(g, 5, 5, 10, 5, "W")
    rect(g, 12, 5, 14, 5, "c")
    return g


def sprite_to_img(g, w, h):
    im = Image.new("RGBA", (w, h))
    im.putdata([PAL[g[y][x]] + (255,) for y in range(h) for x in range(w)])
    return im.resize((w * S, h * S), Image.Resampling.NEAREST)


FRONT_IMG = sprite_to_img(front_sprite(), W, H)
SIDE_IMG = sprite_to_img(side_sprite(), D, H)
TOP_IMG = sprite_to_img(top_sprite(), W, D)


def in_poly(x, y, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xin = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if xin > x:
                inside = not inside
    return inside


def footer_corners():
    return [
        (XF, YF + Hf - 1),
        (XF + Wf - 1, YF + Hf - 1 + (Wf - 1) // 2),
        (XF + Wf + Ws - 1, YF + Hf - 1 + (Wf - 1) // 2 - (Ws - 1) // 2),
        (XF + Ws - 1, YF + Hf - 1 - (Ws - 1) // 2),
    ]


def floor_bg(with_shadow=True):
    im = Image.new("RGB", (CW, CH))
    px = im.load()
    tile = 4 * S
    base = footer_corners()
    for y in range(CH):
        for x in range(CW):
            c1 = 2 * y - x
            c2 = 2 * y + x
            seam = (c1 % tile) < 2 or (c2 % tile) < 2
            idx = ((c1 // tile) + (c2 // tile)) & 1
            col = FLOOR_SEAM if seam else (FLOOR_A if idx == 0 else FLOOR_B)
            if with_shadow and in_poly(x + 0.5, y + 0.5, [(a + 64, b + 34) for a, b in base]):
                col = (int(col[0] * 0.58), int(col[1] * 0.58), int(col[2] * 0.58))
            px[x, y] = col
    return im


def checker_bg():
    im = Image.new("RGB", (CW, CH))
    px = im.load()
    tile = 4 * S
    for y in range(CH):
        for x in range(CW):
            px[x, y] = (193, 193, 193) if ((x // tile) + (y // tile)) % 2 == 0 else (128, 128, 128)
    return im


BG_FLOOR = floor_bg(True)
BG_CHECKER = checker_bg()


def paste_front(layer, t):
    out = FRONT_IMG.transform(
        (CW, CH), Image.Transform.AFFINE,
        (1.0, 0.0, -XF, -t / 2.0, 1.0, -YF + t * XF / 2.0),
        resample=Image.Resampling.NEAREST,
    )
    layer.alpha_composite(out)


def paste_side(layer, t):
    x0 = XF + Wf
    out = SIDE_IMG.transform(
        (CW, CH), Image.Transform.AFFINE,
        (1.0, 0.0, -x0, t / 2.0, 1.0, -YF - t * ((Wf - 1) / 2.0) - (t / 2.0) * x0),
        resample=Image.Resampling.NEAREST,
    )
    layer.alpha_composite(out)


def paste_top(layer, t):
    if t < 0.12:
        return
    out = TOP_IMG.transform(
        (CW, CH), Image.Transform.AFFINE,
        (0.5, 1.0 / t, -XF / 2.0 - YF / t, 0.5, -1.0 / t, -XF / 2.0 + YF / t),
        resample=Image.Resampling.NEAREST,
    )
    layer.alpha_composite(out)


def render(t=1.0, bg="floor", dashes=False):
    base = (BG_FLOOR if bg == "floor" else BG_CHECKER).copy().convert("RGBA")
    faces = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    paste_top(faces, t)
    paste_side(faces, t)
    paste_front(faces, t)

    alpha = faces.getchannel("A")
    dil = alpha.filter(ImageFilter.MaxFilter(9))
    outline = Image.new("RGBA", (CW, CH), OUTLINE + (255,))
    outline.putalpha(dil)
    base = Image.alpha_composite(base, outline)
    base = Image.alpha_composite(base, faces).convert("RGB")

    if dashes:
        draw = ImageDraw.Draw(base)
        x = XF + Wf - 1
        for y in range(YF, YF + Hf):
            if (y // 14) % 2 == 0:
                draw.line([(x, y), (x + 1, y)], fill=(250, 248, 242), width=1)
    return base


def font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def label(draw, text, cx, y, fnt, fill=(244, 240, 232)):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


def comparison_sheet(stills, captions):
    pw, ph = 420, 522
    pad, top, gap = 36, 86, 28
    w = pad * 2 + pw * 3 + gap * 2
    h = top + ph + 30
    sheet = Image.new("RGB", (w, h), (27, 23, 34))
    draw = ImageDraw.Draw(sheet)
    fnt = font(24)
    for i, (im, cap) in enumerate(zip(stills, captions)):
        x = pad + i * (pw + gap)
        sheet.paste(im.resize((pw, ph), Image.Resampling.LANCZOS), (x, top))
        label(draw, cap, x + pw / 2, 34, fnt)
    return sheet


def preview_sheet(frames):
    pw, ph = 300, 373
    pad, top, gap = 28, 64, 20
    w = pad * 2 + pw * 2 + gap
    h = top + ph * 2 + gap + pad
    sheet = Image.new("RGB", (w, h), (27, 23, 34))
    draw = ImageDraw.Draw(sheet)
    fnt = font(18)
    caps = ["01  FLAT", "02  SHEAR 35%", "03  SHEAR 70%", "04  ISOMETRIC"]
    for i, (im, cap) in enumerate(zip(frames, caps)):
        x = pad + (i % 2) * (pw + gap)
        y = top + (i // 2) * (ph + gap)
        sheet.paste(im.resize((pw, ph), Image.Resampling.LANCZOS), (x, y))
        label(draw, cap, x + pw / 2, y - 26, fnt)
    return sheet


def ease(t):
    return t * t * (3 - 2 * t)


def main():
    flat = render(0.0, "checker", dashes=True)
    shear = render(0.5, "checker")
    iso = render(1.0, "floor")
    flat.save(OUT / "flat.png")
    shear.save(OUT / "shear.png")
    iso.save(OUT / "isometric.png")
    comparison_sheet([flat, shear, iso], ["01  DRAW FLAT", "02  SHEAR 2:1", "03  ISOMETRIC"]).save(OUT / "comparison.png")

    N_MORPH, N_HOLD = 42, 18
    frames = []
    for i in range(N_MORPH):
        t = ease(i / (N_MORPH - 1))
        frames.append(render(t, "checker"))
    for _ in range(N_HOLD):
        frames.append(render(1.0, "floor"))
    preview_sheet([frames[0], frames[15], frames[27], frames[-1]]).save(OUT / "preview.png")

    gif_frames = frames[::2] + [frames[-1]]
    gif_frames[0].save(
        OUT / "demo.gif", save_all=True, append_images=gif_frames[1:],
        duration=70, loop=0, optimize=True,
    )

    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        with tempfile.TemporaryDirectory() as tmp:
            for i, im in enumerate(frames):
                im.save(Path(tmp) / f"frame_{i:03d}.png")
            subprocess.run([
                ffmpeg, "-y", "-v", "error", "-framerate", "30",
                "-i", str(Path(tmp) / "frame_%03d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                "-movflags", "+faststart", str(OUT / "demo.mp4"),
            ], check=True)
    else:
        print("ffmpeg not found: skipped demo.mp4")

    print("wrote", ", ".join(sorted(p.name for p in OUT.iterdir())))


if __name__ == "__main__":
    main()
