"""Cut characters, heads and props out of contact sheets (refs/*.jpg|png on a plain light background) into clean transparent PNGs.

usage (project dir):
  python -I <skill>/scripts/sheet_cut.py scan      -> out/cut_scan/<sheet>.jpg with a number on every part
  python -I <skill>/scripts/sheet_cut.py cut       -> assets/cutouts/<sheet>/<name>.png + manifest.json (cut, paper removed, heads faded, head boxes)
  python -I <skill>/scripts/sheet_cut.py patches   -> out/cut_scan/patches_N.jpg: near-white areas still inside a cutout (magenta), with the
                                                      seed box to paste into "_gaps" if it is trapped paper and not a shirt or an eye
Names: script/cut_names.json
{
  "C1_hero": {"0": ["body_front", "body"], "4": ["head_happy", "head"], "9": ["pose_point", "body"],
              "boxes": {"nurse": ["body", 0.10, 0.52, 0.18, 0.97]}},     manual box, fractions of the sheet (white figure, multi-part icon)
  "_gaps": {"C1_hero/body_front": [[0.42, 0.6, 0.58, 0.88]]},            seed boxes on trapped paper, fractions of the cutout
                                                                         add "strict" as a 5th value when white cloth, glass or chrome is next to it
  "_floor": {"P4_props/bed": 0.62},                                      prop with a floor shadow: clear crumbs below this height (bodies: automatic)
  "_halo": ["P3_props/crate"],                                           a soft glow around the item: strip everything pale outside the ink
  "_keep": ["C1_hero/nurse"]                                             never clean these (white clothes shade like paper)
}
Unnamed parts are skipped; a sheet with no entry gets automatic names. kind: body | head | prop. Name action poses pose_* or rider_*: cutlib
never swaps heads on those. Each run starts from the sheet again, so it is safe to repeat.
"""
import glob
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np

REFS, CUT, SCAN, NAMES = "refs", "assets/cutouts", "out/cut_scan", "script/cut_names.json"
TOL = 34
MIN_AREA = 2500


def sheets():
    return {os.path.splitext(os.path.basename(f))[0]: f for f in sorted(glob.glob(REFS + "/*.jpg") + glob.glob(REFS + "/*.png"))}


def fg_mask(img):
    b = np.concatenate([img[:6].reshape(-1, 3), img[-6:].reshape(-1, 3), img[:, :6].reshape(-1, 3), img[:, -6:].reshape(-1, 3)])
    bg = np.median(b, axis=0)
    d = np.abs(img.astype(np.int16) - bg[None, None, :].astype(np.int16)).max(axis=2)
    # shadows are a darker neutral grey: treat low-chroma pixels only slightly darker than bg as background
    chroma = img.max(axis=2).astype(np.int16) - img.min(axis=2).astype(np.int16)
    m = ((d > TOL) | ((chroma > 28) & (d > 14))).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    # fill holes (white eyes, frosting, paper) enclosed by outlines
    h, w = m.shape
    ff = m.copy()
    mask = np.zeros((h + 2, w + 2), np.uint8)
    cv2.floodFill(ff, mask, (0, 0), 255)
    return m | cv2.bitwise_not(ff), bg


def components(img):
    m, bg = fg_mask(img)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < MIN_AREA or w < 30 or h < 30:
            continue
        if (w > 12 * h or h > 12 * w):   # divider lines
            continue
        out.append({"i": i, "bbox": [int(x), int(y), int(w), int(h)], "area": int(a), "cx": float(cen[i][0]), "cy": float(cen[i][1])})
    # reading order: row bands by vertical overlap, then x
    out.sort(key=lambda c: c["cy"])
    rows = []
    for c in out:
        if rows and abs(c["cy"] - np.mean([r["cy"] for r in rows[-1]])) < 0.5 * max(80, np.median([r["bbox"][3] for r in rows[-1]])):
            rows[-1].append(c)
        else:
            rows.append([c])
    ordered = [c for r in rows for c in sorted(r, key=lambda c: c["cx"])]
    return ordered, lab, m


def scan():
    os.makedirs(SCAN, exist_ok=True)
    for s, f in sheets().items():
        img = cv2.imread(f)
        vis = img.copy()
        comps = components(img)[0]
        for k, c in enumerate(comps):
            x, y, w, h = c["bbox"]
            cv2.rectangle(vis, (x, y), (x + w, y + h), (40, 40, 220), 4)
            cv2.putText(vis, str(k), (x + 6, y + 50), cv2.FONT_HERSHEY_SIMPLEX, 1.8, (40, 40, 220), 5)
        q = 1100 / img.shape[1]
        cv2.imwrite(f"{SCAN}/{s}.jpg", cv2.resize(vis, None, fx=q, fy=q, interpolation=cv2.INTER_AREA))
        print(s, len(comps), "parts")


def fill_holes(m):
    ff = m.copy()
    cv2.floodFill(ff, np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8), (0, 0), 255)
    return m | cv2.bitwise_not(ff)


def feather(m):
    return cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8), 1), (0, 0), 0.7)


def box_cut(img, box):
    """Manual box: outline/colour OR brighter than the page, holes filled, largest blob kept (floor shadows are darker: dropped)."""
    H, W = img.shape[:2]
    x0, y0, x1, y1 = int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H)
    crop = img[y0:y1, x0:x1]
    f = crop.astype(np.float32)
    bg = np.median(np.concatenate([crop[:4].reshape(-1, 3), crop[-4:].reshape(-1, 3), crop[:, :4].reshape(-1, 3), crop[:, -4:].reshape(-1, 3)]), 0)
    m = ((np.sqrt(((f - bg) ** 2).sum(2)) > TOL) | (f.max(2) - f.min(2) > 28) | (f.mean(2) > bg.mean() + 9)).astype(np.uint8) * 255
    m = fill_holes(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)))
    n, lab, st, _ = cv2.connectedComponentsWithStats((m > 0).astype(np.uint8), 8)
    if n > 1:
        m = ((lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))) * 255).astype(np.uint8)
    return np.dstack([crop, feather(m)])


def part_cut(img, lab, c, pad=6):
    x, y, w, h = c["bbox"]
    y0, y1, x0, x1 = max(0, y - pad), min(img.shape[0], y + h + pad), max(0, x - pad), min(img.shape[1], x + w + pad)
    a = (lab[y0:y1, x0:x1] == c["i"]).astype(np.uint8) * 255
    return np.dstack([img[y0:y1, x0:x1], feather(fill_holes(a))])


def light(im):
    b = im[..., :3].astype(int)
    return b.mean(2), b.max(2) - b.min(2)


def clean(im, hi=242.5):
    """Open paper: near-neutral light pixels connected to the transparent outside (leg gaps, floor patches) become transparent.
    Whites closed in by an ink line (shirts, eyes, documents) stay."""
    a, (lum, ch) = im[..., 3], light(im)
    cand = (a > 0) & (lum > 186) & (lum < hi) & (ch < 20)
    clear = a < 40
    _, lab = cv2.connectedComponents((clear | cand).astype(np.uint8), connectivity=4)
    seeds = np.unique(lab[clear])
    reach = np.isin(lab, seeds[seeds > 0]) & cand
    reach = cv2.morphologyEx(reach.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
    na = a.copy()
    na[reach] = 0
    edge = cv2.dilate(reach.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~reach
    na[edge] = np.minimum(na[edge], cv2.GaussianBlur(na, (3, 3), 0)[edge])
    return np.dstack([im[..., :3], na])


def gaps(im, boxes):
    """Trapped paper: the light region under each seed box, up to the ink line around it, becomes transparent."""
    a, (lum, ch) = im[..., 3], light(im)
    H, W = a.shape
    labs = [cv2.connectedComponents(((a > 0) & (lum > l) & (ch < c)).astype(np.uint8), connectivity=4)[1] for l, c in ((168, 34), (233, 13))]
    kill = np.zeros_like(a, bool)
    for x0, y0, x1, y1, *strict in boxes:
        lab = labs[bool(strict)]
        ids, n = np.unique(lab[int(y0 * H):int(y1 * H) + 1, int(x0 * W):int(x1 * W) + 1], return_counts=True)
        for i, k in zip(ids, n):
            if i and k > 25:
                kill |= lab == i
    return drop(im, kill, lum)


def outside(im, ymin=0.8, halo=False):
    """Floor-shadow crumbs around feet and wheels (below ymin), or a whole pale halo: soft areas that touch the transparent outside."""
    a, (lum, ch) = im[..., 3], light(im)
    H = a.shape[0]
    soft = (a > 0) & ((lum > 158) if halo else (lum > 168) & (ch < 34))
    soft[:0 if halo else int(ymin * H)] = False
    clear = cv2.dilate((a < 40).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    _, lab = cv2.connectedComponents(soft.astype(np.uint8), connectivity=4)
    ids = np.unique(lab[clear & soft])
    out = drop(im, np.isin(lab, ids[ids > 0]), lum)
    n, lab, st, _ = cv2.connectedComponentsWithStats((out[..., 3] > 40).astype(np.uint8), connectivity=8)
    small = [i for i in range(1, n) if st[i][4] < (400 if halo else 60) and (halo or st[i][1] > 0.7 * H)]
    out[..., 3][np.isin(lab, small)] = 0
    return out


def drop(im, kill, lum):
    a = im[..., 3].copy()
    ring = cv2.dilate(kill.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~kill
    a[kill] = 0
    a[ring] = np.minimum(a[ring], np.clip((235 - lum[ring]) * 1.8, 0, 255)).astype(np.uint8)  # eat the light rim, never the ink
    return np.dstack([im[..., :3], a])


def trim(im, pad=4):
    ys, xs = np.where(im[..., 3] > 8)
    return im[max(0, ys.min() - pad):ys.max() + pad, max(0, xs.min() - pad):xs.max() + pad]


def head_box_body(a, frac=0.12):
    """Head box of a full-body cutout: per row, the contiguous run under the top of the hair (ignores raised arms/props)."""
    H, W = a.shape
    m = a > 128
    ys = np.where(m.any(1))[0]
    top = ys.min()
    c = float(np.where(m[top:top + 4].any(0))[0].mean())
    best = (0, c - 1, c + 1)
    for y in range(top, min(H, int(top + H * frac))):
        row = m[y]
        if not row.any():
            continue
        xs = np.where(row)[0]
        ci = int(xs[np.argmin(np.abs(xs - c))])
        l = ci
        while l > 0 and row[l - 1]:
            l -= 1
        r = ci
        while r < W - 1 and row[r + 1]:
            r += 1
        if r - l > best[0] and (r - l) < 0.9 * W:
            best = (r - l, l, r)
    wpx, l, r = best
    hh = wpx * 1.12
    return [round(l / W, 4), round(top / H, 4), round(wpx / W, 4), round(hh / H, 4)]


def head_box(a, frac=0.2):
    """Head box of a full-body cutout: rows from the top of the hair down to the narrowest point (neck) in the top `frac`."""
    H = a.shape[0]
    ys, xs = np.where(a > 128)
    top = ys.min()
    lim = min(H, int(top + H * frac))
    widths = [(a[y] > 128).sum() for y in range(top, lim)]
    if not widths:
        return None
    # neck = narrowest row after the widest head row
    wi = int(np.argmax(widths[: max(1, len(widths) * 2 // 3)]))
    nk = wi + int(np.argmin(widths[wi:])) if wi < len(widths) - 1 else len(widths) - 1
    y0, y1 = top, top + nk
    cols = np.where((a[y0:y1] > 128).any(0))[0]
    return [round(cols.min() / a.shape[1], 4), round(y0 / H, 4), round((cols.max() - cols.min()) / a.shape[1], 4), round((y1 - y0) / H, 4)]


def neck_fade(im):
    """Expression bust -> head only: shoulders fade out below the narrowest row, so the head sits on a body's own neck."""
    a = im[..., 3].astype(np.float32)
    H = a.shape[0]
    widths = (a > 128).sum(1)
    lo, hi = int(H * 0.55), int(H * 0.9)
    nk = lo + int(np.argmin(widths[lo:hi]))
    ramp = np.clip((nk + 0.02 * H - np.arange(H)) / (0.05 * H), 0, 1)
    return trim(np.dstack([im[..., :3], (a * ramp[:, None]).astype(np.uint8)]))


def cut():
    names = json.load(open(NAMES, encoding="utf-8")) if os.path.exists(NAMES) else {}
    gap, floor, halo, keep = names.pop("_gaps", {}), names.pop("_floor", {}), set(names.pop("_halo", [])), set(names.pop("_keep", []))

    def save(man, s, name, kind, im, extra):
        key = f"{s}/{name}"
        if key not in keep:
            im = clean(im)
            if key in halo:
                im = outside(im, halo=True)
            elif key in floor or kind == "body":
                im = outside(im, floor.get(key, 0.8))
            if key in gap:
                im = gaps(im, gap[key])
        todo = [(name, kind, im)]
        if kind == "head":
            todo.append(("f" + name if name.startswith("head") else name.replace("head_", "fhead_", 1) if "head_" in name else "fhead_" + name, "fhead", neck_fade(im)))
        for n, k, p in todo:
            if k == "fhead" and f"{s}/{n}" in gap:
                p = gaps(p, gap[f"{s}/{n}"])
            f = f"{CUT}/{s}/{n}.png"
            cv2.imwrite(f, p)
            e = {"name": n, "sheet": s, "kind": k, "src": f, "size": [p.shape[1], p.shape[0]], **extra}
            if k == "body":
                e["headbox"] = head_box_body(p[..., 3])
            elif k == "fhead":
                e["headbox"] = head_box(p[..., 3], 0.98)
            man.append(e)

    def one(sf):
        (s, f), man = sf, []
        img = cv2.imread(f)
        comps, lab, _ = components(img)
        cfg, extra = names.get(s), {}
        if cfg is None:
            cfg, extra = {}, {"auto_named": True}
            for k, c in enumerate(comps):
                _, _, w, h = c["bbox"]
                kind = "body" if h > 1.7 * w and h > 500 else "head" if 0.7 < h / w < 1.4 and h < 420 else "prop"
                cfg[str(k)] = [f"p{k:02d}_{kind}", "prop" if kind == "head" else kind]
        os.makedirs(f"{CUT}/{s}", exist_ok=True)
        for k, c in enumerate(comps):
            if str(k) in cfg:
                name, kind, *more = cfg[str(k)]
                save(man, s, name, kind, part_cut(img, lab, c), dict(extra, **(more[0] if more else {})))
        for name, (kind, *box) in cfg.get("boxes", {}).items():
            save(man, s, name, kind, box_cut(img, box), {})
        print(s, len(man), "cutouts")
        return man

    with ThreadPoolExecutor(4) as ex:
        man = [e for m in ex.map(one, sheets().items()) for e in m]
    have = {f'{e["sheet"]}/{e["name"]}' for e in man}
    for k in [*gap, *floor, *halo, *keep]:
        if k not in have:
            print("WARNING: _gaps/_floor/_halo/_keep names a cutout that does not exist:", k)
    json.dump(man, open(CUT + "/manifest.json", "w", encoding="utf-8"), indent=1)
    print(len(man), "total")


def patches():
    cells, SZ = [], 250
    for e in json.load(open(CUT + "/manifest.json", encoding="utf-8")):
        if e["kind"] == "fhead":
            continue
        im = cv2.imread(e["src"], cv2.IMREAD_UNCHANGED)
        a, (lum, ch) = im[..., 3], light(im)
        H, W = a.shape
        n, lab, st, _ = cv2.connectedComponentsWithStats(((a > 200) & (lum > 232) & (ch < 14)).astype(np.uint8), connectivity=4)
        big = [i for i in range(1, n) if st[i][4] > max(60, 0.0012 * (a > 40).sum())]
        if not big:
            continue
        v = im[..., :3].copy()
        v[a < 40] = (230, 190, 120)
        for j, i in enumerate(big):
            v[lab == i] = (255, 0, 255)
            x, y, w, h = [int(q) for q in st[i][:4]]
            cv2.putText(v, str(j), (x, y + 14), 0, 0.6, (0, 0, 255), 2)
            print(f'{e["sheet"]}/{e["name"]} #{j}: [{x / W:.2f}, {y / H:.2f}, {(x + w) / W:.2f}, {(y + h) / H:.2f}]')
        q = min((SZ - 6) / W, (SZ - 30) / H)
        v = cv2.resize(v, None, fx=q, fy=q)
        c = np.full((SZ, SZ, 3), 255, np.uint8)
        c[:v.shape[0], :v.shape[1]] = v
        cv2.putText(c, e["name"][:28], (2, SZ - 8), 0, 0.42, (0, 0, 0), 1)
        cells.append(c)
    os.makedirs(SCAN, exist_ok=True)
    for p in range(0, len(cells), 24):
        g = cells[p:p + 24]
        g += [np.full((SZ, SZ, 3), 255, np.uint8)] * (24 - len(g))
        cv2.imwrite(f"{SCAN}/patches_{p // 24}.jpg", np.vstack([np.hstack(g[r * 6:r * 6 + 6]) for r in range(4)]))
    print(len(cells), "cutouts with enclosed near-white areas")


if __name__ == "__main__":
    {"scan": scan, "cut": cut, "patches": patches}[sys.argv[1]]()
