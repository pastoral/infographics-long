"""0-token look check on stills (HyperFrames snapshots or any PNG/JPG folder) before rendering.

usage:  python -I scripts/look_check.py <dir_or_files...> [--sheet out.jpg]
Prints per still: Lum (106-165), Sat (92-140), vignette ratio (0.93-1.01), dark-ink % (pixels with luma < 20: lineless
frames stay low, < 6 %), and a PASS/FAIL flag. --sheet writes a <=4-frame-wide contact sheet (<= 1200 px) for a viewer.
Typical loop:  npx hyperframes snapshot --at 2,8,15,30   ->   python -I <skill>/scripts/look_check.py .hyperframes/artifacts/snapshots/<id>
"""
import glob
import os
import sys

import numpy as np
from PIL import Image


def metrics(p):
    im = Image.open(p).convert("RGB").resize((480, 270))
    L = np.asarray(im.convert("L"), np.float32)
    S = np.asarray(im.convert("HSV"), np.float32)[..., 1]
    q = 45
    corners = np.mean([L[:q, :q].mean(), L[:q, -q:].mean(), L[-q:, :q].mean(), L[-q:, -q:].mean()])
    vig = corners / max(1.0, L[90:180, 160:320].mean())
    ink = (L < 20).mean() * 100
    return L.mean(), S.mean(), vig, ink


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sheet = sys.argv[sys.argv.index("--sheet") + 1] if "--sheet" in sys.argv else None
    if sheet in args:
        args.remove(sheet)
    files = []
    for a in args:
        files += sorted(glob.glob(os.path.join(a, "*.png")) + glob.glob(os.path.join(a, "*.jpg"))) if os.path.isdir(a) else [a]
    files = [f for f in files if "contact-sheet" not in f]
    print(f"{'still':<34} {'Lum':>5} {'Sat':>5} {'vig':>5} {'ink%':>5}  flag")
    for f in files:
        l, s, v, k = metrics(f)
        bad = [n for n, ok in (("lum", 106 <= l <= 165), ("sat", 92 <= s <= 140), ("vig", 0.9 <= v <= 1.05), ("ink", k < 6)) if not ok]
        print(f"{os.path.basename(f)[:34]:<34} {l:5.0f} {s:5.0f} {v:5.2f} {k:5.1f}  {'PASS' if not bad else 'CHECK ' + ','.join(bad)}")
    print("Per-still flags are hints (an abstract dark scene may sit outside range); the per-chapter medians in qa_long.py decide.")
    if sheet and files:
        ims = [Image.open(f).convert("RGB").resize((300, 169)) for f in files[:16]]
        cols = min(4, len(ims)); rows = (len(ims) + cols - 1) // cols
        S = Image.new("RGB", (300 * cols, 169 * rows))
        for i, im in enumerate(ims):
            S.paste(im, ((i % cols) * 300, (i // cols) * 169))
        S.save(sheet, quality=85)
        print("sheet:", sheet)


if __name__ == "__main__":
    main()
