"""Cutout helpers (contact-sheet cutouts in assets/cutouts, made by scripts/sheet_cut.py, see manifest.json).
Copy to <project>/script/. Guide: references/stack_cutouts.md.

Every helper returns (html, js) for a storyboard shot's "html"/"js" (js uses the shot timeline `tl`, local seconds).
- char(): body cutout + expression-head swaps on the head anchor (headbox), 2-frame blinks, breathing + sway, contact shadow
- prop(): any cutout as an <img>, optional pop / float / spin
- ink_css(): thin dark outlines on code-drawn set shapes (matches the sheets' inked look)
- depth(): light wash, floor shading, blurred foreground layer, set/foreground parallax against the camera creep
"""
import json
import os
import zlib

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = {f'{e["sheet"]}/{e["name"]}': e for e in json.load(open(os.path.join(HERE, "assets", "cutouts", "manifest.json"), encoding="utf-8"))}
INK = "#2b2633"


def m(key):
    return MAN[key]


def r(x):
    return round(float(x), 3)


def char(sid, cid, body, x, y, h, dur, heads=(), blink=None, flip=False, z=3, shadow=True, sway=0.7, breathe=0.012, k=1.04, cls=""):
    """body/heads/blink = manifest keys ("C1_maya/body_front", "C1_maya/fhead_shocked"); heads = [(t_local, key|None)].
    x, y = feet centre in set px; h = display height of the body cutout."""
    if "/pose_" in body or "/rider_" in body:
        # double-face glitch: sheet heads are drawn at a different angle than pose bodies, so a swapped head
        # never sits cleanly on them. Pose bodies keep their own face; life comes from sway/breathe.
        heads, blink = [], None
    b = m(body)
    W, H = b["size"]
    w = h * W / H
    hx, hy, hw, hh = b["headbox"]
    el = f"{sid}-{cid}"
    keys = []
    for _, kk in heads:
        if kk and kk not in keys:
            keys.append(kk)
    if blink and blink not in keys:
        keys.append(blink)
    imgs = ""
    for i, kk in enumerate(keys):
        f = m(kk)
        fW, fH = f["size"]
        fx, fy, fw, fh = f["headbox"]
        iw = hw * w * k / fw
        ih = iw * fH / fW
        left = hx * w + hw * w / 2 - (fx + fw / 2) * iw
        top = hy * h - fy * ih
        imgs += f'<img id="{el}-h{i}" src="{f["src"]}" style="position:absolute;left:{r(left)}px;top:{r(top)}px;width:{r(iw)}px;height:{r(ih)}px;opacity:0" alt="">'
    sh = (f'<div style="position:absolute;left:{r(x - w * 0.36)}px;top:{r(y - h * 0.03)}px;width:{r(w * 0.72)}px;height:{r(h * 0.06)}px;border-radius:50%;'
          f'background:radial-gradient(closest-side, rgba(40,30,45,.32), rgba(40,30,45,0));z-index:{z}"></div>') if shadow else ""
    html = (sh + f'<div id="{el}" class="{cls}" style="position:absolute;left:{r(x - w / 2)}px;top:{r(y - h)}px;width:{r(w)}px;height:{r(h)}px;z-index:{z};transform-origin:50% 100%">'
            f'<div id="{el}-in" style="position:absolute;inset:0;transform-origin:50% 100%;{"transform:scaleX(-1);" if flip else ""}">'
            f'<img src="{b["src"]}" style="position:absolute;left:0;top:0;width:100%;height:100%" alt="">{imgs}</div></div>')
    js = []
    seed = zlib.crc32(el.encode()) % 97
    period = 1.4 + (seed % 5) * 0.12
    n = max(1, int(dur / period) + 1)
    if sway:
        js.append(f"tl.fromTo('#{el}', {{rotation: {-sway}}}, {{rotation: {sway}, duration: {r(period)}, ease: 'sine.inOut', repeat: {n}, yoyo: true, immediateRender: true}}, 0);")
    if breathe:
        js.append(f"tl.fromTo('#{el}', {{scaleY: 1}}, {{scaleY: {1 + breathe}, duration: {r(period * 0.7)}, ease: 'sine.inOut', repeat: {int(n * 1.5) + 1}, yoyo: true, immediateRender: true}}, 0);")
    # head state over time
    idx = {kk: i for i, kk in enumerate(keys)}
    for t, kk in sorted(heads, key=lambda a: a[0]):
        for kk2, i in idx.items():
            if kk2 == blink:
                continue
            js.append(f"tl.set('#{el}-h{i}', {{opacity: {1 if kk2 == kk else 0}}}, {r(max(0, t))});")
    if blink:
        bi = idx[blink]
        t = 0.9 + (seed % 7) * 0.25
        hs = sorted(heads, key=lambda q: q[0])
        def state(tt):
            cur = None
            for t0, kk in hs:
                if t0 <= tt:
                    cur = kk
            return cur
        while t < dur - 0.2:
            if state(t) is not None or state(t + 0.12) is not None:
                t += 0.7
                continue
            js.append(f"tl.set('#{el}-h{bi}', {{opacity: 1}}, {r(t)}); tl.set('#{el}-h{bi}', {{opacity: 0}}, {r(t + 3 / 30)});")
            t += 2.4 + ((seed + int(t * 10)) % 13) * 0.12
    return html, "\n".join(js)


def head_px(body, x, y, h):
    """Head centre (set px) of a body cutout placed with feet at (x, y) and height h: for punch-ins."""
    b = m(body)
    W, H = b["size"]
    w = h * W / H
    hx, hy, hw, hh = b["headbox"]
    return x - w / 2 + (hx + hw / 2) * w, y - h + (hy + hh / 2) * h


def prop(sid, pid, key, x, y, w, rot=0, z=3, pop=None, flt=None, extra="", shadow=False):
    p = m(key)
    W, H = p["size"]
    h = w * H / W
    el = f"{sid}-{pid}"
    sh = (f'<div style="position:absolute;left:{r(x - w * 0.42)}px;top:{r(y + h / 2 - h * 0.05)}px;width:{r(w * 0.84)}px;height:{r(h * 0.1)}px;border-radius:50%;'
          f'background:radial-gradient(closest-side, rgba(40,30,45,.28), rgba(40,30,45,0));z-index:{z}"></div>') if shadow else ""
    html = sh + (f'<img id="{el}" src="{p["src"]}" style="position:absolute;left:{r(x - w / 2)}px;top:{r(y - h / 2)}px;width:{r(w)}px;height:{r(h)}px;'
                 f'z-index:{z};transform:rotate({rot}deg);{extra}" alt="">')
    js = []
    if pop is not None:
        js.append(f"tl.fromTo('#{el}', {{scale: 0.3, opacity: 0, rotation: {rot - 8}}}, {{scale: 1, opacity: 1, rotation: {rot}, duration: 0.32, ease: 'back.out(1.7)', immediateRender: true}}, {r(pop)});")
    if flt:
        t0, t1 = flt
        js.append(f"tl.fromTo('#{el}', {{y: -6}}, {{y: 6, duration: 1.1, ease: 'sine.inOut', repeat: {int((t1 - t0) / 1.1) + 1}, yoyo: true, immediateRender: false}}, {r(t0)});")
    return html, "\n".join(js)


def ink_css(sid, sel="rect, path, ellipse, polygon"):
    parts = ", ".join(f"#{sid}-cam .il-set {s.strip()}" for s in sel.split(","))
    return (f'<style>{parts} {{ stroke: {INK}; stroke-width: 2.4; stroke-opacity: .9; stroke-linejoin: round; }}'
            f' #{sid}-cam .il-set .amb, #{sid}-cam .il-set > rect:first-of-type {{ stroke: none; }}</style>')


def depth(sid, dur, kind="room", px=40):
    """Light wash + floor shading + blurred foreground + parallax (set drifts against the camera, foreground with it)."""
    html = (f'<div style="position:absolute;left:-120px;top:-80px;width:2160px;height:1240px;z-index:2;pointer-events:none;'
            f'background:radial-gradient(ellipse 60% 55% at 72% 28%, rgba(255,244,220,.30), rgba(255,244,220,0) 70%),'
            f'linear-gradient(180deg, rgba(30,25,45,0) 62%, rgba(30,25,45,.13) 100%)"></div>')
    fg = ""
    if kind == "room":  # blurred foreground plant, bottom-left, nearest layer
        fg = (f'<svg id="{sid}-fg" viewBox="0 0 300 420" width="360" height="504" style="position:absolute;left:-150px;top:640px;z-index:8;filter:blur(7px);opacity:.95">'
              f'<path d="M150 420 L150 230" stroke="#5a3d2a" stroke-width="14"/><ellipse cx="90" cy="230" rx="70" ry="150" fill="#2f7d4a" transform="rotate(-25 90 230)"/>'
              f'<ellipse cx="210" cy="200" rx="64" ry="160" fill="#3f9a5c" transform="rotate(20 210 200)"/><ellipse cx="150" cy="150" rx="50" ry="150" fill="#4aa86a"/></svg>')
    elif kind == "sky":
        fg = (f'<svg id="{sid}-fg" viewBox="0 0 400 200" width="520" height="260" style="position:absolute;left:1560px;top:930px;z-index:8;filter:blur(6px)">'
              + "".join(f'<path d="M{40 + i * 60} 200 L{55 + i * 60} {60 + (i * 37) % 60} L{70 + i * 60} 200 Z" fill="{["#3f9a5c", "#2f7d4a"][i % 2]}"/>' for i in range(6)) + '</svg>')
    html += fg
    js = (f"tl.fromTo('#{sid}-cam .il-set', {{x: 0}}, {{x: {px}, duration: {r(dur)}, ease: 'none', immediateRender: true}}, 0);"
          + (f"tl.fromTo('#{sid}-fg', {{x: 0}}, {{x: {-px * 2.2}, duration: {r(dur)}, ease: 'none', immediateRender: true}}, 0);" if fg else ""))
    return html, js


def join(*parts):
    return "".join(p[0] for p in parts), "\n".join(p[1] for p in parts if p[1])
