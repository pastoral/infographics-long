"""Sticker thumbnail: denoised, brightened cutouts with a white outline and shadow on one or two sun-ray backgrounds -> 1280x720.

usage (project dir):  python -I <skill>/templates/publish/thumb_stickers.py spec.json     Run AFTER thumbs.py if both write the same file.
{ "out": "thumbs/thumb_C_split.jpg",
  "bg": [ {"colors": ["#ffba14", "#ffd64a"], "center": [320, 400]}, {"colors": ["#162c80", "#2646b0"], "center": [990, 400]} ],
  "stickers": [ {"src": "assets/cutouts/C3/body.png", "h": 535, "x": 165, "y": 425},
                {"src": "assets/cutouts/P2/card.png", "h": 238, "x": 645, "y": 380, "rot": -6, "sat": 1.45, "con": 1.22} ],
  "labels": [ {"text": "THEN", "x": 40, "y": 36, "size": 100, "fill": "#181c3e"} ] }
All numbers are px in the 1280x720 result; x/y = sticker centre; h = the cutout's height before rotation. One bg = full frame, two = split with a
slanted white divider. Later stickers sit on top, so an object listed last can straddle the divider and cover part of both sides.
Per sticker: sat, con, bri (boost), "rim": false (keep fine hair or thin outlines), "feet": source px at the bottom to clear of floor specks.
"""
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H, K = 2560, 1440, 2  # composed at 2x
FONT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "remotion-chart", "public", "montserrat-var.woff2")


def rays(c1, c2, cx, cy):
    im = Image.new("RGB", (W, H), c1)
    d = ImageDraw.Draw(im)
    for k in range(0, 24, 2):
        d.polygon([(cx, cy)] + [(cx + 4000 * math.cos(t), cy + 4000 * math.sin(t)) for t in (k * math.pi / 12, (k + 1) * math.pi / 12)], fill=c2)
    return im


def clean(im, h, sat=1.22, con=1.12, bri=1.05, rim=True, feet=0):
    """denoise, drop stray specks, upscale to height h with a smooth edge, then brighten and sharpen"""
    a = np.array(im); al = a[..., 3]
    if feet:                                                    # floor specks stuck to the shoe soles
        al = al.copy(); al[-feet:] = cv2.morphologyEx(al, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))[-feet:]
    n, lab, st, _ = cv2.connectedComponentsWithStats((al > 60).astype(np.uint8), connectivity=8)
    big = 1 + int(np.argmax(st[1:, 4]))
    al = np.where(lab == big, al, 0).astype(np.uint8)
    ys, xs = np.where(al > 60); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    rgb = a[..., :3].copy()
    core = cv2.erode((al > 200).astype(np.uint8), np.ones((3, 3), np.uint8))         # bleed clean colour outward over the pale rim
    grow = core if rim else (al > 60).astype(np.uint8)
    rgb = cv2.inpaint(rgb, ((grow == 0) & (cv2.dilate(grow, np.ones((9, 9), np.uint8)) == 1)).astype(np.uint8), 3, cv2.INPAINT_TELEA)
    rgb = cv2.fastNlMeansDenoisingColored(rgb, None, 5, 8, 5, 15)
    rgb, al = rgb[y0:y1, x0:x1], al[y0:y1, x0:x1]
    w = round((x1 - x0) * h / (y1 - y0))
    rgb = cv2.resize(rgb, (w, h), interpolation=cv2.INTER_CUBIC)
    for _ in range(2): rgb = cv2.bilateralFilter(rgb, 9, 22, 7)
    al = cv2.GaussianBlur(cv2.resize(al, (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), max(1.5, h / (y1 - y0) * .9))
    al = np.clip((al.astype(float) - 110) * 5, 0, 255).astype(np.uint8)
    p = Image.fromarray(rgb)
    p = ImageEnhance.Brightness(ImageEnhance.Contrast(ImageEnhance.Color(p).enhance(sat)).enhance(con)).enhance(bri)
    p = p.filter(ImageFilter.UnsharpMask(3, 90, 3)); p.putalpha(Image.fromarray(al))
    return p


def put(im, a, x, y, rot=0, o=16):
    """white sticker outline + soft shadow; x, y = centre"""
    b = Image.new("RGBA", (a.width + 4 * o, a.height + 4 * o)); b.paste(a, (2 * o, 2 * o))
    if rot: b = b.rotate(rot, Image.BICUBIC, expand=True)
    al = np.array(b.split()[3]); k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * o + 1, 2 * o + 1))
    ring = Image.fromarray(cv2.GaussianBlur(cv2.dilate(al, k), (0, 0), 1.2))
    st = Image.new("RGBA", b.size, (255, 255, 255, 0)); st.putalpha(ring)
    q = (round(x - b.width / 2), round(y - b.height / 2))
    sh = Image.new("L", im.size, 0); sh.paste(ring, (q[0] + 12, q[1] + 26)); sh = sh.filter(ImageFilter.GaussianBlur(24)).point(lambda v: int(v * .5))
    im.paste((10, 14, 40), (0, 0), sh); im.paste(st, q, st); im.paste(b, q, b)


def main():
    sp = json.load(open(sys.argv[1], encoding="utf-8"))
    bg = [rays(*b["colors"], *[v * K for v in b.get("center", [640, 400])]) for b in sp["bg"]]
    im = bg[0]
    if len(bg) > 1:
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).polygon([(1300, 0), (W, 0), (W, H), (1260, H)], fill=255)
        im.paste(bg[1], (0, 0), m)
        ImageDraw.Draw(im).polygon([(1262, 0), (1322, 0), (1298, H), (1238, H)], fill="white")
    for s in sp.get("stickers", []):
        a = clean(Image.open(s["src"]).convert("RGBA"), round(s["h"] * K), s.get("sat", 1.22), s.get("con", 1.12), s.get("bri", 1.05), s.get("rim", True), s.get("feet", 0))
        put(im, a, s["x"] * K, s["y"] * K, s.get("rot", 0), s.get("outline", 8) * K)
    d = ImageDraw.Draw(im)
    for q in sp.get("labels", []):
        f = ImageFont.truetype(FONT, q.get("size", 100) * K)
        f.set_variation_by_axes([900])
        l, t, r, b = d.textbbox((0, 0), q["text"], font=f)
        x, y = q["x"] * K, q["y"] * K
        d.rounded_rectangle([x, y, x + r - l + 104, y + b - t + 64], 28, fill=q.get("fill", "#e81c24"))
        d.text((x + 52 - l, y + 32 - t), q["text"], font=f, fill=q.get("color", "white"))
    os.makedirs(os.path.dirname(sp["out"]) or ".", exist_ok=True)
    im.resize((1280, 720), Image.LANCZOS).save(sp["out"], quality=95, subsampling=0)
    print(sp["out"])


if __name__ == "__main__":
    main()
