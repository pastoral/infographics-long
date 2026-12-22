"""Contact sheets that cover EVERY shot (start, every ~2 s, end), so glitches that a few sampled frames miss are seen.

usage (project dir):  python -I <skill>/scripts/review_sheets.py <video.mp4> <outdir> [t0 t1]
16 labelled frames per sheet (shot id + time), 1920 px wide. Give each sheet to a viewer with references/VIEWER_BRIEFS.md §3.
"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

v, out = sys.argv[1:3]
a, b = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (0, 1e9)
os.makedirs(out, exist_ok=True)
ts = []
for s in json.load(open("storyboard.json", encoding="utf-8"))["shots"]:
    t0, t1 = s["t0"], s["t1"]
    if not a <= t0 < b:
        continue
    x = t0 + min(0.7, (t1 - t0) / 2)
    while x < t1 - 0.9:
        ts.append((s["id"], x))
        x += 2.1
    ts.append((s["id"], max(t0, t1 - 0.2)))
try:
    F = ImageFont.truetype("arialbd.ttf", 18)
except OSError:
    F = ImageFont.load_default()
n = miss = 0
for k in range(0, len(ts), 16):
    im = Image.new("RGB", (4 * 480, 4 * 294), "black")
    d = ImageDraw.Draw(im)
    for j, (sid, t) in enumerate(ts[k:k + 16]):
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", v, "-frames:v", "1", "-vf", "scale=480:270", "-f", "rawvideo",
                            "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        x, y = j % 4 * 480, j // 4 * 294
        if len(r) == 480 * 270 * 3:
            im.paste(Image.frombytes("RGB", (480, 270), r), (x, y + 24))
        else:
            miss += 1
        d.text((x + 6, y + 2), f"{sid}  {t:.1f}s", fill="yellow", font=F)
    n += 1
    im.save(f"{out}/s{n:02d}.jpg", quality=88)
print(len(ts), "frames,", n, "sheets,", miss, "frames missing from the video")
