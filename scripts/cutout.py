"""Flow Hybrid: turn Google Flow images on a pure white background into clean transparent cutouts (no white halo).

usage:  python -I scripts/cutout.py <in.png|dir> <out_dir> [--method flood|rembg] [--tol 14] [--sheet out/contact.jpg]

flood (default): flood-fill the white background from every border pixel with a FIXED range (cv2.FLOODFILL_FIXED_RANGE,
  loDiff/upDiff = tol) so white INSIDE the character (shirts, eyes, papers) stays opaque, then a 1 px alpha erode +
  0.6 px feather to kill the fringe. Needs the prompt's "isolated on pure solid #FFFFFF white background, no floor shadow".
rembg: neural matting for images whose background is not clean white (slower; keeps soft hair edges).
--sheet writes a labelled contact sheet of all cutouts on a checkerboard for the user's approval gate.
"""
import glob
import os
import sys

import cv2
import numpy as np


def flood_cut(img, tol=14):
    h, w = img.shape[:2]
    mask = np.zeros((h + 2, w + 2), np.uint8)
    flags = 4 | cv2.FLOODFILL_FIXED_RANGE | cv2.FLOODFILL_MASK_ONLY | (255 << 8)
    work = img.copy()
    for x in range(0, w, 7):
        for y in (0, h - 1):
            if mask[y + 1, x + 1] == 0 and work[y, x].min() > 235:
                cv2.floodFill(work, mask, (x, y), 0, (tol,) * 3, (tol,) * 3, flags)
    for y in range(0, h, 7):
        for x in (0, w - 1):
            if mask[y + 1, x + 1] == 0 and work[y, x].min() > 235:
                cv2.floodFill(work, mask, (x, y), 0, (tol,) * 3, (tol,) * 3, flags)
    alpha = 255 - mask[1:-1, 1:-1]
    alpha = cv2.erode(alpha, np.ones((3, 3), np.uint8), iterations=1)
    alpha = cv2.GaussianBlur(alpha, (0, 0), 0.6)
    return np.dstack([img, alpha])


def rembg_cut(img):
    from rembg import remove
    rgba = remove(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    return cv2.cvtColor(np.asarray(rgba), cv2.COLOR_RGBA2BGRA)


def trim(rgba, pad=8):
    ys, xs = np.where(rgba[..., 3] > 8)
    if not len(xs):
        return rgba
    return rgba[max(0, ys.min() - pad):ys.max() + pad, max(0, xs.min() - pad):xs.max() + pad]


def sheet(files, out):
    from PIL import Image, ImageDraw
    tiles = []
    for f in files:
        im = Image.open(f).convert("RGBA"); im.thumbnail((280, 280))
        bg = Image.new("RGBA", (300, 320), (255, 255, 255, 255)); d = ImageDraw.Draw(bg)
        for y in range(0, 300, 20):
            for x in range(0, 300, 20):
                if (x // 20 + y // 20) % 2:
                    d.rectangle([x, y, x + 19, y + 19], fill=(220, 220, 220, 255))
        bg.alpha_composite(im, ((300 - im.width) // 2, (300 - im.height) // 2))
        d.text((6, 302), os.path.basename(f)[:40], fill=(0, 0, 0, 255)); tiles.append(bg)
    cols = 5; rows = (len(tiles) + cols - 1) // cols
    S = Image.new("RGB", (300 * cols, 320 * rows), "white")
    for i, t in enumerate(tiles):
        S.paste(t.convert("RGB"), ((i % cols) * 300, (i // cols) * 320))
    S.save(out, quality=88); print("sheet:", out)


def main():
    src, out = sys.argv[1], sys.argv[2]
    method = sys.argv[sys.argv.index("--method") + 1] if "--method" in sys.argv else "flood"
    tol = int(sys.argv[sys.argv.index("--tol") + 1]) if "--tol" in sys.argv else 14
    os.makedirs(out, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src, "*.png")) + glob.glob(os.path.join(src, "*.jpg"))) if os.path.isdir(src) else [src]
    done = []
    for f in files:
        img = cv2.imread(f, cv2.IMREAD_COLOR)
        rgba = trim(flood_cut(img, tol) if method == "flood" else rembg_cut(img))
        p = os.path.join(out, os.path.splitext(os.path.basename(f))[0] + ".png")
        cv2.imwrite(p, rgba); done.append(p); print(p)
    if "--sheet" in sys.argv:
        sheet(done, sys.argv[sys.argv.index("--sheet") + 1])


if __name__ == "__main__":
    main()
