"""Scene helpers for shots built from cutouts + code (stack_cutouts.md). Copy cutlib.py, bgs.py and this file into <project>/script/.

Helpers return HTML, a GSAP string, or (html, js) for a storyboard shot's "html" / "js". Times are seconds local to the shot; positions are
1920x1080 frame px, x/y = centre (CH and C.char: feet centre). W() gives a spoken word's film time: subtract the shot's t0.
  words    W                         tweens   FT SET POP FADE DROP SLIDE COUNT
  pieces   IMG IMGH TXT CARDD TAG XMARK+XJS SLAMBOX+SLAMJS person_svg KIN (big word-synced caption)
  people   CH                        places   ROOM AIR (over a library set)  ENV (a bgs.py environment)
  charts   chart_frame, line_el+DRAW, BAR, dot_el+POP: every chart must draw gradually, never sit empty
  boards   STEP_PUNCHES              return   out(html, js, cam=..., punches=..., sfx=...)
These are tools, not a look to repeat: colours, plates, slams and layouts must follow this video's variety.json.
"""
import json
import os

import bgs as B
import cutlib as C

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORDS = json.load(open(os.path.join(HERE, "voice", "words.json"), encoding="utf-8"))
INK = C.INK
FONT = "font-family:Montserrat,sans-serif"
CARD = f"position:absolute;background:#fff;border-radius:22px;border:3px solid {INK};box-shadow:0 16px 36px rgba(22,20,47,.22)"
RED, GOLD, BLUE, GREEN, GREY, NAVY = "#e52521", "#f5a623", "#4689b3", "#3fae5a", "#9aa3b5", "#21243c"  # set these to the video's palette


def W(sub, after, default=None):
    """Global start time of the first word containing `sub` at or after `after`."""
    for w in WORDS:
        if w["s"] >= after - 0.02 and sub.lower() in w["w"].lower():
            return w["s"]
    return default if default is not None else after


def J(v):
    return json.dumps(v)


def FT(sel, a, b, t, ir=True):
    b = dict(b)
    b.setdefault("immediateRender", ir)
    return f"tl.fromTo({J(sel)}, {J(a)}, {J(b)}, {round(max(0, t), 3)});"


def SET(sel, v, t):
    return f"tl.set({J(sel)}, {J(v)}, {round(max(0, t), 3)});"


def POP(sel, t, s0=0.3, rot=0):
    return FT(sel, {"scale": s0, "opacity": 0, "rotation": rot - 6 if rot else 0}, {"scale": 1, "opacity": 1, "rotation": rot, "duration": 0.32, "ease": "back.out(1.7)"}, t)


def FADE(sel, t, d=0.3, a=0, b=1):
    return FT(sel, {"opacity": a}, {"opacity": b, "duration": d}, t)


def DROP(sel, t, dy=-500, d=0.45):
    return FT(sel, {"y": dy, "opacity": 0}, {"keyframes": [{"opacity": 1, "duration": 0.01}, {"y": 0, "duration": d, "ease": "bounce.out"}]}, t)


def SLIDE(sel, t, dx=0, dy=0, d=0.5, ease="power3.out"):
    return FT(sel, {"x": dx, "y": dy, "opacity": 0}, {"x": 0, "y": 0, "opacity": 1, "duration": d, "ease": ease}, t)


def COUNT(eid, a, b, t, d=0.9, dec=0, pre="", suf="", comma=True):
    fmt = f"o.v.toFixed({dec})" if dec else ("Math.round(o.v).toLocaleString('en-US')" if comma else "Math.round(o.v)")
    return (f"(() => {{ const o = {{v: {a}}}, e = document.getElementById('{eid}'); tl.to(o, {{v: {b}, duration: {d}, ease: 'power2.out', "
            f"onUpdate: () => {{ e.textContent = '{pre}' + {fmt} + '{suf}'; }} }}, {round(max(0, t), 3)}); }})();")


def IMG(key, x, y, w, eid="", z=4, extra="", op=None):
    m = C.m(key)
    h = w * m["size"][1] / m["size"][0]
    o = f"opacity:{op};" if op is not None else ""
    i = f'id="{eid}" ' if eid else ""
    return f'<img {i}src="{m["src"]}" style="position:absolute;left:{x - w / 2:.1f}px;top:{y - h / 2:.1f}px;width:{w}px;height:{h:.1f}px;z-index:{z};{o}{extra}" alt="">'


def IMGH(key, x, y, h, eid="", **k):
    m = C.m(key)
    return IMG(key, x, y, h * m["size"][0] / m["size"][1], eid, **k)


def TXT(eid, x, y, text, size=60, color=NAVY, w=1200, z=6, extra="", weight=900):
    return (f'<div id="{eid}" style="position:absolute;left:{x - w / 2}px;top:{y - size * 0.6:.0f}px;width:{w}px;text-align:center;{FONT};'
            f'font-size:{size}px;font-weight:{weight};color:{color};line-height:1.1;z-index:{z};{extra}">{text}</div>')


def CARDD(eid, x, y, w, h, inner="", z=4, extra=""):
    return f'<div id="{eid}" style="{CARD};left:{x - w / 2}px;top:{y - h / 2}px;width:{w}px;height:{h}px;z-index:{z};{FONT};{extra}">{inner}</div>'


def TAG(eid, x, y, text, bg=RED, size=34, z=7, rot=0, color="#fff"):
    return (f'<div id="{eid}" style="position:absolute;left:{x}px;top:{y}px;transform:translate(-50%,-50%) rotate({rot}deg);z-index:{z};{FONT};'
            f'background:{bg};color:{color};font-weight:900;font-size:{size}px;padding:10px 24px;border-radius:12px;border:3px solid {INK};white-space:nowrap">{text}</div>')


def XMARK(eid, x, y, w=520, z=8):
    bar = lambda k, r: (f'<div id="{eid}{k}" style="position:absolute;left:{x - w / 2}px;top:{y - 22}px;width:{w}px;height:44px;border-radius:22px;'
                        f'background:{RED};border:3px solid {INK};z-index:{z};transform:rotate({r}deg);transform-origin:50% 50%"></div>')
    return bar("a", 35) + bar("b", -35)


def XJS(eid, t):
    return (FT(f"#{eid}a", {"scaleX": 0}, {"scaleX": 1, "duration": 0.14, "ease": "power3.out"}, t)
            + FT(f"#{eid}b", {"scaleX": 0}, {"scaleX": 1, "duration": 0.14, "ease": "power3.out"}, t + 0.14))


def ROOM(sid, dur, px=36):
    return C.join((C.ink_css(sid), ""), C.depth(sid, dur, "room", px))


def AIR(sid, dur, px=30):
    return C.depth(sid, dur, "none", px)


def CH(sid, cid, body, x, y, h, dur, heads=(), blink=None, **k):
    return C.char(sid, cid, body, x, y, h, dur, heads=list(heads), blink=blink, **k)


def ENV(sid, dur, bgfn, kind="none", px=30, **k):
    """A bgs.py environment (hospital, home, shop, factory, plain) + light wash/parallax from C.depth."""
    dh, dj = C.depth(sid, dur, kind, px)
    return bgfn(sid, **k) + dh, dj + FT(f"#{sid}-bg", {"x": 0}, {"x": px, "duration": dur, "ease": "none"}, 0)


def SLAMBOX(eid, x, y, text, size=140, rot=-3, z=9):
    """In-shot red slam (same look as the overlay slam) for spots where the overlay would cover content."""
    return (f'<div id="{eid}" style="position:absolute;left:{x}px;top:{y}px;transform:translate(-50%,-50%) rotate({rot}deg);z-index:{z};{FONT};'
            f'background:{RED};color:#fff;font-weight:900;font-size:{size}px;line-height:1.05;padding:6px 34px 10px;border-radius:14px;border:4px solid {INK};'
            f'box-shadow:0 14px 0 rgba(43,38,51,.25);white-space:nowrap">{text}</div>')


def SLAMJS(eid, t, rot=-3):
    return FT(f"#{eid}", {"scale": 2.2, "opacity": 0, "rotation": rot - 8}, {"scale": 1, "opacity": 1, "rotation": rot, "duration": 0.22, "ease": "power4.in"}, t)


def out(html, js, **extra):
    d = {"html": html, "js": js}
    d.update(extra)
    return d


def person_svg(color, w=46):
    h = w * 1.5
    return (f'<svg viewBox="0 0 40 60" width="{w}" height="{h:.0f}"><circle cx="20" cy="12" r="10" fill="{color}" stroke="{INK}" stroke-width="2"/>'
            f'<path d="M4 58 Q4 26 20 26 Q36 26 36 58 Z" fill="{color}" stroke="{INK}" stroke-width="2"/></svg>')


def chart_frame(eid, x, y, w, h, title, xlabels, ylabels=(), z=4, bg="#fff"):
    """White inked chart card; returns (html, plot box (px, py, pw, ph) in frame coords)."""
    px, py, pw, ph = x - w / 2 + 120, y - h / 2 + 110, w - 190, h - 190
    grid = "".join(f'<line x1="{px}" y1="{py + ph * f:.0f}" x2="{px + pw}" y2="{py + ph * f:.0f}" stroke="#e2e8ee" stroke-width="2"/>' for f in (0, .25, .5, .75, 1))
    xl = "".join(f'<text x="{px + pw * f:.0f}" y="{py + ph + 46}" text-anchor="middle" font-size="30" font-weight="700" fill="#6b7385">{t}</text>' for f, t in xlabels)
    yl = "".join(f'<text x="{px - 18}" y="{py + ph * f + 10:.0f}" text-anchor="end" font-size="28" font-weight="700" fill="#6b7385">{t}</text>' for f, t in ylabels)
    html = (CARDD(eid, x, y, w, h, z=z, extra=f"background:{bg}")
            + f'<svg id="{eid}-svg" viewBox="0 0 1920 1080" width="1920" height="1080" style="position:absolute;left:0;top:0;z-index:{z + 1};{FONT}">{grid}{xl}{yl}'
            f'<text x="{x - w / 2 + 50}" y="{y - h / 2 + 66}" font-size="40" font-weight="900" fill="{NAVY}">{title}</text>')
    return html, (px, py, pw, ph)


def path_d(pts):
    return "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts)


def DRAW(sel, t, d=1.0, ease="power1.inOut"):
    # tween the SVG attribute: it is scaled by pathLength=1. The CSS property (strokeDashoffset) is written in px and is
    # not, which made lines jump from empty to fully drawn instead of drawing gradually.
    return FT(sel, {"attr": {"stroke-dashoffset": 1}}, {"attr": {"stroke-dashoffset": 0}, "duration": d, "ease": ease}, t)


def line_el(eid, pts, color, width=9, dash=False):
    da = 'stroke-dasharray="0.02 0.015"' if dash else 'stroke-dasharray="1" stroke-dashoffset="1"'
    return f'<path id="{eid}" d="{path_d(pts)}" pathLength="1" {da} fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'


def dot_el(eid, x, y, color, r=14):
    return f'<circle id="{eid}" cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}" stroke="{INK}" stroke-width="3" style="transform-box:fill-box;transform-origin:50% 50%"/>'


def KIN(eid, text, y, size, tin, tout, color=NAVY, x=960, plate=None, stretch=False, z=8):
    """Big animated caption: slams in, creeps while it holds, lifts out. plate = highlight colour behind the text."""
    st = f"background:{plate};padding:4px 38px;border-radius:22px;border:5px solid {INK};box-shadow:0 14px 0 rgba(22,20,47,.18);" if plate else ""
    h = (f'<div style="position:absolute;left:{x - 960}px;top:{y - size * .62:.0f}px;width:1920px;text-align:center;z-index:{z};{FONT};line-height:1.12">'
         f'<div id="{eid}" style="display:inline-block;white-space:nowrap;font-size:{size}px;font-weight:900;letter-spacing:-2px;color:{color};{st}">{text}</div></div>')
    hold = max(0.1, tout - tin - 0.5)
    mid = [{"scaleX": 1.28, "scaleY": .9, "duration": 0.45, "ease": "power3.out"}, {"scaleX": 1.16, "scaleY": 1, "duration": hold, "ease": "elastic.out(1,0.4)"}] if stretch else [{"scale": 1.05, "duration": hold, "ease": "none"}]
    j = FT(f"#{eid}", {"scale": 1.9, "opacity": 0, "y": 0, "rotation": -4}, {"keyframes": [{"scale": 1, "opacity": 1, "rotation": 0, "duration": 0.24, "ease": "power4.out"}] + mid + [{"opacity": 0, "y": -70, "duration": 0.2, "ease": "power2.in"}]}, tin)
    return h, j


def STEP_PUNCHES(t0, d, every=2.6):
    """Gentle punch-ins for the action-step board (keeps the outro cut rate; 1.08x keeps tracker + both cards in frame)."""
    k = max(1, int(d // every) - (1 if d % every < 1.5 else 0))
    return [{"t": round(t0 + (j + 1) * d / (k + 1), 3), "to": ({"s": 1.08, "x": -40, "y": 10} if j % 2 == 0 else {"s": 1.03})} for j in range(k)]


def BAR(eid, x, base, w, h, color, t, d=0.8):
    """(svg <rect>, js): a chart bar that grows up from y = base. Animates the y/height attributes: scaleY on SVG drifts off its baseline."""
    return (f'<rect id="{eid}" x="{x:.1f}" y="{base:.1f}" width="{w:.1f}" height="0" rx="8" fill="{color}" stroke="{INK}" stroke-width="3"/>',
            FT(f"#{eid}", {"attr": {"y": base, "height": 0}}, {"attr": {"y": round(base - h, 1), "height": round(h, 1)}, "duration": d, "ease": "power2.out"}, t))
