"""High-CTR 1280x720 YouTube thumbnails from the video's own frames -> thumbs/thumb_A_face.jpg, thumb_B_number.jpg,
thumb_C_split.jpg + thumbs/preview.jpg (the three at small size, as they appear in a feed).

usage (from the project dir):  python -I <skill>/templates/publish/thumbs.py [thumbs.json]
Grab caption-free frames first:  npx hyperframes snapshot --at 12.4,95.0 ... (captions off: set captions.json "enabled": false,
rebuild, snapshot, then turn them back on) and copy the PNGs to thumbs/src/.
thumbs.json (coordinates in 1920x1080 source pixels):
{
  "A": {"frame": "thumbs/src/a.png", "crop": [700, 80, 1700, 642], "words": ["BANKRUPT"], "sub": "in 30 days?", "ring": [1250, 330, 170]},
  "B": {"frame": "thumbs/src/b.png", "crop": [0, 0, 1920, 1080], "number": "8%", "label": "THE END OF CHEAP MONEY"},
  "C": {"left": "thumbs/src/c1.png", "right": "thumbs/src/c2.png", "left_crop": [...], "right_crop": [...], "words": ["NOW", "2030"]},
  "D": {"frame": "thumbs/src/d.png", "crop": [...], "words": ["WHO PAYS?"], "pos": "bottom-left", "box": false},
  "accent": "#f5a623", "accent_text": "#16142f"
}
Pick the layouts that fit variety.json "thumb_style"; you do not need A, B and C. D covers object, map, scene, document and question
("words" may be empty; "pos": top|bottom + -left|-right; "box": coloured bar or outlined text; "mark": [x0, y0, x1, y1] draws a
highlighter box). "accent" replaces the red everywhere: change it, the layout and the crop from one video to the next.
Rules: one face with one emotion or one giant number; 1-3 words, never the title repeated; 2-3 colours (accent,
white, dark slate); keep the bottom-right 230x60 clear (YouTube timestamp); readable at 168x94 (check preview.jpg).
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(os.path.dirname(HERE), "remotion-chart", "public", "montserrat-var.woff2")
W, H = 1280, 720
RED, INK, WHITE = (229, 37, 33), (33, 36, 60), (255, 255, 255)   # RED = the accent; thumbs.json "accent" replaces it
ACC_TEXT = WHITE


def font(size, weight=900):
    try:
        f = ImageFont.truetype(FONT, size)
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
        return f
    except Exception:
        return ImageFont.truetype("arialbd.ttf", size)


def crop_fill(path, box=None):
    im = Image.open(path).convert("RGB")
    if box:
        im = im.crop(tuple(box))
    r = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * r + 0.5), int(im.height * r + 0.5)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))


def bar_text(d, xy, text, size, fill=None, color=None, pad=(26, 10)):
    color = color or (ACC_TEXT if fill is None else WHITE)
    fill = fill or RED
    f = font(size)
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    x, y = xy
    d.rounded_rectangle([x, y, x + r - l + 2 * pad[0], y + b - t + 2 * pad[1] + 8], 14, fill=fill)
    d.text((x + pad[0] - l, y + pad[1] - t + 4), text, font=f, fill=color)
    return y + b - t + 2 * pad[1] + 8


def stroke_text(d, xy, text, size, fill=WHITE, stroke=INK, sw=10, anchor="la"):
    d.text(xy, text, font=font(size), fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)


def make_A(c):
    im = crop_fill(c["frame"], c.get("crop"))
    im = Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), 0.0)
    d = ImageDraw.Draw(im)
    if "ring" in c:
        x, y, r = c["ring"]
        sx, sy = W / (c["crop"][2] - c["crop"][0]) if c.get("crop") else W / 1920, H / (c["crop"][3] - c["crop"][1]) if c.get("crop") else H / 1080
        cx, cy = (x - (c["crop"][0] if c.get("crop") else 0)) * sx, (y - (c["crop"][1] if c.get("crop") else 0)) * sy
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=RED, width=14)
    y = 40
    for w in c.get("words", [])[:2]:
        y = bar_text(d, (40, y), w.upper(), 112) + 12
    if c.get("sub"):
        stroke_text(d, (46, y + 6), c["sub"], 54)
    return im


def make_B(c):
    im = crop_fill(c["frame"], c.get("crop")).filter(ImageFilter.GaussianBlur(3))
    im = Image.blend(im, Image.new("RGB", im.size, (22, 20, 47)), 0.45)
    d = ImageDraw.Draw(im)
    stroke_text(d, (W // 2, 330), c["number"], 330, fill=WHITE, stroke=RED, sw=14, anchor="mm")
    if c.get("label"):
        f = font(56)
        l, t, r, b = d.textbbox((0, 0), c["label"], font=f)
        bar_text(d, ((W - (r - l) - 52) // 2, 540), c["label"], 56)
    return im


def make_C(c):
    a, b = crop_fill(c["left"], c.get("left_crop")), crop_fill(c["right"], c.get("right_crop"))
    im = Image.new("RGB", (W, H))
    im.paste(a.crop((W // 4, 0, W // 4 + W // 2, H)), (0, 0))
    im.paste(b.crop((W // 4, 0, W // 4 + W // 2, H)), (W // 2, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(W // 2 - 10, 0), (W // 2 + 22, 0), (W // 2 + 10, H), (W // 2 - 22, H)], fill=WHITE)
    words = c.get("words", ["NOW", "THEN"])
    bar_text(d, (40, 40), words[0].upper(), 96, fill=INK)
    bar_text(d, (W // 2 + 50, 40), words[1].upper(), 96)
    return im


def make_D(c):
    im = crop_fill(c["frame"], c.get("crop"))
    x0, y0, x1, y1 = c.get("crop") or (0, 0, 1920, 1080)
    if c.get("mark"):
        k = max(W / (x1 - x0), H / (y1 - y0))
        ox, oy = ((x1 - x0) * k - W) / 2, ((y1 - y0) * k - H) / 2
        a, b, e, f = c["mark"]
        box = [(a - x0) * k - ox, (b - y0) * k - oy, (e - x0) * k - ox, (f - y0) * k - oy]
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle(box, 10, fill=RED + (70,), outline=RED + (255,), width=10)
        im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(im)
    words, size, pos = c.get("words", [])[:2], c.get("size", 116), c.get("pos", "bottom-left")
    y = 40 if pos.startswith("top") else H - 40 - len(words) * int(size * 1.25)
    for w in words:
        l, t, r, b = d.textbbox((0, 0), w, font=font(size))
        x = 44 if pos.endswith("left") else W - 44 - (r - l) - (52 if c.get("box") else 0)
        if c.get("box"):
            bar_text(d, (x, y), w, size)
        else:
            stroke_text(d, (x, y), w, size, sw=12)
        y += int(size * 1.25)
    return im


def main():
    global RED, ACC_TEXT
    spec = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "thumbs.json", encoding="utf-8"))
    rgb = lambda s: tuple(int(s.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    RED = rgb(spec["accent"]) if spec.get("accent") else RED
    ACC_TEXT = rgb(spec["accent_text"]) if spec.get("accent_text") else ACC_TEXT
    os.makedirs("thumbs", exist_ok=True)
    outs = []
    for key, fn, name in (("A", make_A, "thumb_A_face.jpg"), ("B", make_B, "thumb_B_number.jpg"), ("C", make_C, "thumb_C_split.jpg"), ("D", make_D, "thumb_D_scene.jpg")):
        if key in spec:
            p = os.path.join("thumbs", name)
            fn(spec[key]).save(p, quality=92)
            outs.append(p); print(p)
    prev = Image.new("RGB", (max(3, len(outs)) * 346 + 10, 210), (15, 15, 15))
    for i, p in enumerate(outs):
        prev.paste(Image.open(p).resize((336, 189)), (10 + i * 346, 10))
    prev.save("thumbs/preview.jpg", quality=88)
    print("thumbs/preview.jpg  (check readability at feed size)")


if __name__ == "__main__":
    main()
