"""Build a HyperFrames project for an infographic-long video from JSON (never hand-edit the generated HTML).

usage:  python -I scripts/build_project.py <project_dir> [--range 0 90]

Reads (all paths relative to the project dir):
  storyboard.json   shots, chapters, palette, channel                       (schema: references/stack_pure_code.md §2)
  overlays.json     pills, name/bio cards, slams, stamps, bubbles, number slams, FACT SOURCE bar, chapter cards
  captions.json     caption options (keywords, red words, fixes)   — optional
  voice/words.json  [{w, s, e}] word timings from scripts/words.py
Writes:
  index.html, compositions/<shot>.html, compositions/overlays.html, compositions/captions.html, assets/js/* (rig libs)
--range a b  only writes shots that overlap [a, b) seconds and sets the root duration to b (for pilots/look checks).

Design rules encoded here (see references/STYLE_BIBLE.md §4 and EDIT_GRAMMAR.md):
- every shot = .whip > .shake > .cam layers; the cam ALWAYS creeps (default push 1.00 -> 1.08 + 30 px drift if no cam given); sets carry ambient motion
- whipIn on a shot auto-adds whipOut on the previous shot (5 f out + 6 f in = 11 f = 0.37 s)
- "transIn": true | "<style>" on a shot uses look.transition (or that style) instead of the whip; styles: TRANSITIONS below
- slams take "style" (or look.emphasis; EMPHASIS below) and the colour look.accent; "bar" is the default
- "bar" slams and stamps add a 4-frame shake to the shot under them; the other emphasis styles do not
- captions sit at bottom 106 px while a FACT SOURCE item is visible, 58 px otherwise
"""
import html
import json
import os
import re
import shutil
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
FPS = 30
# Look layer (STYLE_BIBLE §1): the editorial palette is light, so every shot gets a colourist grade and a static
# slate vignette to land in Lum 106-165 / Sat 92-140 / vignette 0.93-1.01. Override per project with storyboard
# "look": {"grade": "<css filter>", "vignette": 0.0-0.5}; a shot can opt out with "grade": false.
GRADE = "brightness(0.94) saturate(1.45) contrast(1.12)"          # light editorial sets
GRADE_DARK = "brightness(1.37) saturate(1.05) contrast(1.08)"     # dark sets: textured, data_center, vault, night
DARK_SETS = {"textured", "data_center", "vault"}
VIGNETTE = 0.1
TRANSITIONS = {"whip", "slide", "rise", "zoom_through", "pull_back", "dip", "iris", "wipe", "cut"}
EMPHASIS = {"bar", "marker", "plain", "tag", "underline", "band", "typed", "block"}
NO_GLOW_KINDS = {"map", "action"}
MOTION = 1.5   # multiplies every shot's creep delta (zoom and pan); storyboard "look": {"motion": x} or per shot "motion"


def shot_grade(s):
    g = s.get("grade", True)
    if g is False:
        return "none"
    if isinstance(g, str):
        return g
    dark = s.get("set") in DARK_SETS or (s.get("setOpts") or {}).get("night")
    return GRADE_DARK if dark else GRADE
E = html.escape


def load(p, default=None):
    if not os.path.exists(p):
        if default is not None:
            return default
        sys.exit(f"build_project: missing {p}")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def r3(x):
    return round(float(x), 4)


# ----------------------------------------------------------------------------------------------------------- shots
SHOT_CSS = """
#root { position: absolute; inset: 0; overflow: hidden; background: #f0eeed; }
#root .whip, #root .shake, #root .cam { position: absolute; inset: 0; transform-origin: 50% 50%; }
#root .il-char, #root .il-prop { will-change: transform; }
#root .il-card { position: absolute; z-index: 6; background: #fff; border-radius: 18px; box-shadow: 0 14px 40px rgba(22,20,47,.22); overflow: hidden; }
#root .il-card video, #root .il-full video { width: 100%; height: 100%; object-fit: cover; display: block; }
#root .il-full { position: absolute; inset: 0; z-index: 6; }
#root .il-dim { position: absolute; z-index: 5; inset: -60px; background: rgba(15,22,38,.45); }
"""


def js_val(v):
    return json.dumps(v, ensure_ascii=False)


def shot_html(shot, prev_whip_out, words, palette):
    sid = shot["id"]
    t0, t1 = float(shot["t0"]), float(shot["t1"])
    dur = t1 - t0
    loc = lambda t: r3(float(t) - t0)
    body, js = [], []
    vid_html = ""
    # background: plate (Flow) or code set
    if shot.get("plate"):
        body.append(f'<img class="il-plate" src="{E(shot["plate"])}" style="position:absolute;left:-96px;top:-54px;width:2112px;height:1188px;object-fit:cover" alt="">')
    else:
        opts = dict(palette.get("set", {}))
        # no sun-ray glow on map or action shots ("kind": "map" | "action", or any shot in a chapter with pace "action")
        if shot.get("kind") in NO_GLOW_KINDS or shot.get("_pace") == "action":
            opts["rays"] = False
        opts.update(shot.get("setOpts", {}))
        js.append(f"IL.Sets.mount(cam, {js_val(shot.get('set', 'gradient'))}, {js_val(opts)});")
    # Flow cutouts with pose swaps: [{id, src, x, y, w, swaps:[{t, src}]}]
    for c in shot.get("cutouts", []):
        cid = f"{sid}-{c['id']}"
        imgs = [c["src"]] + [s["src"] for s in c.get("swaps", [])]
        inner = "".join(f'<img class="pose{i}" src="{E(s)}" style="position:absolute;left:0;top:0;width:100%;{"" if i == 0 else "opacity:0;"}" alt="">' for i, s in enumerate(imgs))
        body.append(f'<div id="{cid}" class="il-cut" style="position:absolute;left:{c["x"] - c["w"] / 2}px;top:{c["y"]}px;width:{c["w"]}px;height:{c.get("h", c["w"] * 1.5)}px">{inner}</div>')
        for i, s in enumerate(c.get("swaps", []), start=1):
            js.append(f"document.querySelectorAll('#{cid} img').forEach((im, k) => tl.set(im, {{opacity: k === {i} ? 1 : 0}}, {loc(s['t'])}));")
        js.append(f"IL.Fx.pulse(tl, '#{cid}', 0, {r3(dur)}, 1.6, 1.008);")
    # characters
    for c in shot.get("cast", []):
        cid = f"{sid}-{c['id']}"
        o = {k: v for k, v in c.items() if k not in ("id", "poses", "exprs", "talk", "looks")}
        js.append(f"IL.Rig.mount(cam, '{cid}', {js_val(o)});")
        js.append(f"IL.Rig.idle(tl, '{cid}', 0, {r3(dur)}); IL.Rig.blink(tl, '{cid}', 0, {r3(dur)}, {zlib.crc32(cid.encode()) % 97 + 1});")
        events = [("pose", p["t"], p["pose"], p.get("dur", 0.28)) for p in c.get("poses", [])] + [("expr", e["t"], e["expr"], 0) for e in c.get("exprs", [])]
        for kind, t, name, d in sorted(events, key=lambda e: e[1]):
            if kind == "pose":
                js.append(f"IL.Rig.pose(tl, '{cid}', '{name}', {loc(t)}, {d});")
            else:
                js.append(f"IL.Rig.expr(tl, '{cid}', '{name}', {loc(t)});")
        for a, b in c.get("talk", []):
            ws = [{"s": r3(w["s"] - t0), "e": r3(w["e"] - t0)} for w in words if a <= w["s"] < b]
            js.append(f"IL.Rig.talk(tl, '{cid}', {js_val(ws)});")
        for lk in c.get("looks", []):
            js.append(f"IL.Rig.look(tl, '{cid}', {lk.get('dx', 0)}, {lk.get('dy', 0)}, {loc(lk['t'])});")
    # props
    for p in shot.get("props", []):
        pid = f"{sid}-{p['id']}"
        o = {k: v for k, v in p.items() if k not in ("id", "name", "pop", "float", "pulse")}
        js.append(f"IL.Props.mount(cam, '{pid}', {js_val(p['name'])}, {js_val(o)});")
        if "pop" in p:
            js.append(f"IL.Props.pop(tl, '{pid}', {loc(p['pop'])});")
        if p.get("float", True):  # props bob by default (no dead air); "float": false pins one
            js.append(f"IL.Props.float(tl, '{pid}', {loc(p.get('pop', t0)) + 0.35}, {r3(dur)}, {p.get('amp', 18)});")
        if p.get("pulse"):
            js.append(f"IL.Fx.pulse(tl, '#{pid}', {loc(p.get('pop', t0)) + 0.35}, {r3(dur)});")
    # chart / baked video
    v = shot.get("video")
    if v:
        vs = loc(v.get("start", t0))
        vdur = r3(dur - vs)
        tag = f'<video id="{sid}-vid" class="clip" src="{E(v["src"])}" data-start="{vs}" data-duration="{vdur}" data-track-index="1" muted playsinline></video>'
        if v.get("mode", "card") == "full":
            vid_html = f'<div class="il-full">{tag}</div>'
            body.append(vid_html)
        else:
            x, y, w, h = v.get("x", 330), v.get("y", 150), v.get("w", 1260), v.get("h", 709)
            if v.get("dim", True):
                body.append(f'<div class="il-dim" id="{sid}-dim"></div>')
                js.append(f"tl.fromTo('#{sid}-dim', {{opacity: 0}}, {{opacity: 1, duration: 0.25, immediateRender: true}}, {max(0, vs - 0.25)});")
            body.append(f'<div class="il-card" id="{sid}-card" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">{tag}</div>')
            js.append(f"tl.fromTo('#{sid}-card', {{scale: 0.9, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.3, ease: 'back.out(1.6)', immediateRender: true}}, {max(0, vs - 0.05)});")
    if shot.get("html"):
        body.append(shot["html"])
    # camera
    cam = shot.get("cam", {})
    frm, to = cam.get("from", {"s": 1.0}), cam.get("to", {"s": 1.08, "x": -30})
    m = shot.get("motion", MOTION)  # creep amplitude multiplier: the references never sit still
    to = {k: round(frm.get(k, 1.0 if k == "s" else 0) + (to.get(k, 1.0 if k == "s" else 0) - frm.get(k, 1.0 if k == "s" else 0)) * m, 4) for k in set(frm) | set(to)}
    js.append(f"IL.Cam.creep(tl, '#{sid}-cam', 0, {r3(dur)}, {js_val(frm)}, {js_val(to)});")
    for pu in shot.get("punches", []):
        tgt = dict(pu.get("to", {}))
        if "focus" in pu:  # focus on a character's head
            js.append(f"(() => {{ const h = IL.Rig.head('{sid}-{pu['focus']}'), s = {pu.get('s', 1.6)}; IL.Cam.creep(tl, '#{sid}-cam', {loc(pu['t'])}, {r3(pu.get('dur', t1 - pu['t']))}, {{x: (960 - h.x) * s, y: (540 - h.y) * s + {pu.get('dy', -100)}, s}}, {{x: (960 - h.x) * s * 1.03, y: ((540 - h.y) * s + {pu.get('dy', -100)}) * 1.03, s: s * 1.03}}); }})();")
        else:
            end = pu.get("end", {k: (v * 1.03 if k == "s" else v) for k, v in tgt.items()})
            js.append(f"IL.Cam.creep(tl, '#{sid}-cam', {loc(pu['t'])}, {r3(pu.get('dur', t1 - pu['t']))}, {js_val(tgt)}, {js_val(end)});")
    tin = shot.get("_tin")
    if tin:
        js.append(f"IL.Cam.whipIn(tl, '#{sid}-whip', 0);" if tin == "whip" else f"IL.Cam.transIn(tl, '#{sid}-whip', 0, '{tin}');")
    if prev_whip_out:
        js.append(f"IL.Cam.whipOut(tl, '#{sid}-whip', {r3(dur)});" if prev_whip_out == "whip" else f"IL.Cam.transOut(tl, '#{sid}-whip', {r3(dur)}, '{prev_whip_out}');")
    for st in shot.get("shakes", []):
        js.append(f"IL.Cam.shake(tl, '#{sid}-shake', {loc(st)});")
    if shot.get("ambient", True):  # set drift, smoke, LEDs
        js.append(f"IL.Fx.ambient(tl, '#{sid}-cam', {r3(dur)});")
    if shot.get("js"):
        js.append(shot["js"].replace("$S", sid).replace("$T0", str(t0)))
    js.append(f"tl.set({{}}, {{}}, {r3(dur)});")
    script = "\n      ".join(js)
    return f"""<template>
  <style>{SHOT_CSS}</style>
  <div id="root" data-composition-id="{sid}" data-width="1920" data-height="1080">
    <div class="whip" id="{sid}-whip"><div class="shake" id="{sid}-shake"><div class="cam" id="{sid}-cam">
      {''.join(body)}
    </div></div></div>
  </div>
  <script>
    (() => {{
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      const cam = document.getElementById('{sid}-cam');
      {script}
      window.__timelines["{sid}"] = tl;
    }})();
  </script>
</template>
"""


# -------------------------------------------------------------------------------------------------------- overlays
ICON_SVG = {
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="3" fill="#fff"/><rect x="3" y="5" width="18" height="5" rx="2" fill="#fff" opacity=".6"/><rect x="7" y="2" width="2" height="5" rx="1" fill="#fff"/><rect x="15" y="2" width="2" height="5" rx="1" fill="#fff"/>',
    "pin": '<path d="M12 2a7 7 0 0 1 7 7c0 5-7 13-7 13S5 14 5 9a7 7 0 0 1 7-7z" fill="#fff"/><circle cx="12" cy="9" r="2.6" fill="currentColor"/>',
    "person": '<circle cx="12" cy="8" r="4.2" fill="#fff"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7z" fill="#fff"/>',
    "clock": '<circle cx="12" cy="12" r="9" fill="#fff"/><path d="M12 7v5l3.5 2" stroke="currentColor" stroke-width="2.2" fill="none" stroke-linecap="round"/>',
    "count": '<circle cx="8" cy="9" r="3" fill="#fff"/><circle cx="16" cy="9" r="3" fill="#fff"/><path d="M2 20c0-3 3-5 6-5s6 2 6 5zM10 20c0-3 3-5 6-5s6 2 6 5z" fill="#fff"/>',
    "money": '<circle cx="12" cy="12" r="9" fill="#fff"/><text x="12" y="16.5" text-anchor="middle" font-size="13" font-weight="900" fill="currentColor" font-family="Montserrat">$</text>',
    "chart": '<rect x="4" y="12" width="4" height="8" fill="#fff"/><rect x="10" y="7" width="4" height="13" fill="#fff"/><rect x="16" y="3" width="4" height="17" fill="#fff"/>',
}
ICON_COLOR = {"calendar": "#f5a623", "pin": "#e52521", "person": "#4689b3", "clock": "#29a5dc", "count": "#7b8794", "money": "#3fae5a", "chart": "#4689b3"}

OV_CSS = """
#root { position: absolute; inset: 0; pointer-events: none; font-family: "Montserrat", sans-serif; }
#root .pill { position: absolute; left: 40px; display: flex; align-items: center; gap: 14px; background: #fff; border: 1.5px solid #e2e8ee; border-radius: 12px; padding: 10px 22px 10px 12px; box-shadow: 0 6px 18px rgba(22,20,47,.16); color: #21243c; font-weight: 700; font-size: 30px; transform-origin: 0% 50%; white-space: nowrap; }
#root .pill.noicon { padding: 10px 22px; }
#root .ico { width: 44px; height: 44px; border-radius: 9px; display: flex; align-items: center; justify-content: center; flex: none; }
#root .ico svg { width: 28px; height: 28px; }
#root .name { position: absolute; display: flex; gap: 14px; align-items: center; background: #fff; border: 1.5px solid #e2e8ee; border-radius: 12px; padding: 10px 22px 10px 12px; box-shadow: 0 6px 18px rgba(22,20,47,.16); color: #21243c; transform-origin: 50% 100%; }
#root .name .role { font-size: 20px; font-weight: 400; line-height: 1.15; }
#root .name .nm { font-size: 27px; font-weight: 700; line-height: 1.15; }
#root .bio { position: absolute; background: #fff; border: 1.5px solid #e2e8ee; border-radius: 12px; padding: 16px 24px; box-shadow: 0 6px 18px rgba(22,20,47,.16); color: #21243c; font-size: 23px; font-weight: 600; line-height: 1.45; }
#root .slam { position: absolute; left: 0; right: 0; display: flex; justify-content: center; }
#root .slam > span { background: var(--acc); color: #fff; font-weight: 900; text-transform: uppercase; padding: 6px 40px 10px; border-radius: 10px; line-height: 1; letter-spacing: -1px; box-shadow: 0 16px 40px rgba(0,0,0,.25); }
#root .slam.marker > span { color: #16142f; box-shadow: none; border-radius: 4px; background: linear-gradient(#ffe047, #ffe047) 0 50% / 100% 100% no-repeat; }
#root .slam.plain > span, #root .slam.underline > span { position: relative; background: none; box-shadow: none; text-shadow: 0 0 6px rgba(14,14,34,.95), 0 4px 14px rgba(14,14,34,.85), 0 10px 46px rgba(14,14,34,.8); }
#root .slam.underline > span i { position: absolute; left: 40px; right: 40px; bottom: -14px; height: 14px; border-radius: 7px; background: var(--acc); transform-origin: 0 50%; }
#root .slam.tag > span { background: #fff; color: #16142f; border-radius: 8px; border-bottom: 12px solid var(--acc); }
#root .slam.band > span { width: 100%; text-align: center; border-radius: 0; background: rgba(20,20,43,.94); border-top: 8px solid var(--acc); border-bottom: 8px solid var(--acc); padding: 26px 40px 30px; }
#root .slam.typed > span { background: #1a1d26; text-transform: none; letter-spacing: 0; border-radius: 8px; font-weight: 700; }
#root .slam.block > span { background: #14142b; color: #fff; border-left: 22px solid var(--acc); border-radius: 0; }
#root .stamp { position: absolute; border: 7px solid var(--acc); color: var(--acc); font-weight: 900; text-transform: uppercase; font-size: 96px; padding: 4px 34px; border-radius: 14px; background: rgba(255,255,255,.9); line-height: 1.05; }
#root .bubble { position: absolute; background: #fff; border: 2px solid #d5dfe8; border-radius: 20px; padding: 22px 30px; color: #21243c; font-weight: 700; font-size: 36px; line-height: 1.22; max-width: 640px; box-shadow: 0 10px 30px rgba(22,20,47,.14); }
#root .bubble b { color: #e52521; font-weight: 800; }
#root .bubble .tail { position: absolute; bottom: -22px; width: 0; height: 0; border-left: 18px solid transparent; border-right: 18px solid transparent; border-top: 24px solid #fff; }
#root .source { position: absolute; bottom: 34px; left: 50%; display: flex; border-radius: 8px; overflow: hidden; box-shadow: 0 6px 16px rgba(0,0,0,.2); font-size: 18px; font-weight: 700; transform: translateX(-50%); }
#root .source .k { background: #1a1d26; color: #fff; padding: 8px 14px; letter-spacing: .5px; }
#root .source .v { background: #fff; color: #21243c; padding: 8px 16px; }
#root .chapter { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; }
#root .chapter .veil { position: absolute; inset: 0; backdrop-filter: blur(12px); background: rgba(20,24,36,.32); }
#root .chapter .card { position: relative; background: linear-gradient(#41505f, #2a3644); border: 3px solid rgba(255,255,255,.9); border-radius: 22px; padding: 40px 80px; color: #fff; font-weight: 900; font-size: 68px; text-transform: uppercase; text-align: center; line-height: 1.18; box-shadow: 0 20px 50px rgba(0,0,0,.35); }
#root .num { position: absolute; left: 0; right: 0; text-align: center; color: #fff; font-weight: 900; font-variant-numeric: tabular-nums; letter-spacing: -3px; text-shadow: 0 10px 30px rgba(0,0,0,.18); }
#root .wm { position: absolute; left: 28px; bottom: 26px; display: flex; align-items: center; gap: 10px; background: rgba(22,20,47,0.72); border-radius: 10px; padding: 6px 14px 6px 6px; color: #fff; font-weight: 700; font-size: 20px; }
#root .wm i { width: 34px; height: 34px; border-radius: 7px; background: #29a5dc; display: flex; align-items: center; justify-content: center; font-style: normal; font-weight: 900; font-size: 20px; color: #16142f; }
"""


def icon(name):
    if not name or name == "none":
        return ""
    return f'<div class="ico" style="background:{ICON_COLOR.get(name, "#4689b3")};color:{ICON_COLOR.get(name, "#4689b3")}"><svg viewBox="0 0 24 24">{ICON_SVG.get(name, ICON_SVG["person"])}</svg></div>'


def hl(text, words):
    out = E(text)
    for w in words or []:
        out = out.replace(E(w), f"<b>{E(w)}</b>")
    return out


def overlays_html(items, channel, total, wm_img=None, look=None):
    look = look or {}
    body, js, shakes = [], [], []
    pills = sorted([i for i in items if i["type"] in ("pill", "day")], key=lambda i: i["t0"])
    for i, p in enumerate(pills):
        active = [q for q in pills[:i] if q["t1"] > p["t0"] and q.get("_slot") is not None]
        used = {q["_slot"] for q in active}
        slot = p.get("slot", next(k for k in range(8) if k not in used))
        p["_slot"] = slot
    for n, it in enumerate(items):
        oid = f"ov{n:03d}"
        t0, t1 = r3(it["t0"]), r3(it["t1"])
        d = r3(t1 - t0)
        clip = f'id="{oid}" class="clip" data-start="{t0}" data-duration="{d}" data-track-index="{1 + n % 6}"'
        ty = it["type"]
        inner_id = f"{oid}-i"
        if ty in ("pill", "day"):
            top = 40 + it["_slot"] * 78
            ic = "" if ty == "day" else icon(it.get("icon", "calendar"))
            body.append(f'<div {clip} style="position:absolute;inset:0"><div id="{inner_id}" class="pill{" noicon" if not ic else ""}" style="top:{top}px">{ic}<span>{E(it["text"])}</span></div></div>')
            js.append(f"tl.fromTo('#{inner_id}', {{scale: 0.4, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.28, ease: 'back.out(1.7)', immediateRender: true}}, {t0});")
        elif ty == "name":
            body.append(f'<div {clip} style="position:absolute;inset:0"><div id="{inner_id}" class="name" style="left:{it.get("x", 1300)}px;top:{it.get("y", 70)}px">{icon("person")}<div><div class="role">{E(it.get("role", ""))}</div><div class="nm">{E(it["name"])}</div></div></div></div>')
            js.append(f"tl.fromTo('#{inner_id}', {{scale: 0.5, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.3, ease: 'back.out(1.7)', immediateRender: true}}, {t0});")
        elif ty == "bio":
            lis = "".join(f"<div>• {E(l)}</div>" for l in it["lines"][:4])
            body.append(f'<div {clip} style="position:absolute;inset:0"><div id="{inner_id}" class="bio" style="left:{it.get("x", 80)}px;top:{it.get("y", 120)}px">{lis}</div></div>')
            js.append(f"tl.fromTo('#{inner_id}', {{x: -40, opacity: 0}}, {{x: 0, opacity: 1, duration: 0.3, ease: 'power3.out', immediateRender: true}}, {t0});")
        elif ty == "slam":
            size = it.get("size", 140)
            em = it.get("style", look.get("emphasis", "bar"))
            if em not in EMPHASIS:
                sys.exit(f"overlay slam '{it['text']}' at {t0} s: emphasis '{em}' is not one of {sorted(EMPHASIS)} (for 'none', remove the slam)")
            if em != "bar":
                line = f'<i id="{inner_id}-u"></i>' if em == "underline" else ""
                body.append(f'<div {clip} style="position:absolute;inset:0"><div class="slam {em}" style="top:{it.get("y", 400)}px"><span id="{inner_id}" style="font-size:{size}px">{E(it["text"])}{line}</span></div></div>')
                a, b, dd, ez = {
                    "marker": ("backgroundSize: '0% 100%', opacity: 0.999", "backgroundSize: '100% 100%', opacity: 1", 0.36, "power2.inOut"),
                    "plain": ("y: 46, opacity: 0", "y: 0, opacity: 1", 0.5, "power3.out"),
                    "underline": ("y: 24, opacity: 0", "y: 0, opacity: 1", 0.3, "power3.out"),
                    "tag": ("y: -150, rotation: -9, opacity: 0", "y: 0, rotation: -3, opacity: 1", 0.42, "back.out(1.4)"),
                    "band": ("x: -1920", "x: 0", 0.34, "power3.out"),
                    "typed": ("clipPath: 'inset(0% 100% 0% 0%)'", "clipPath: 'inset(0% 0% 0% 0%)'", 0.05 * max(6, len(it["text"])), f"steps({max(2, len(it['text']))})"),
                    "block": ("scale: 0.86, opacity: 0", "scale: 1, opacity: 1", 0.26, "power3.out"),
                }[em]
                js.append(f"tl.fromTo('#{inner_id}', {{{a}}}, {{{b}, duration: {r3(dd)}, ease: '{ez}', immediateRender: true}}, {t0});")
                if line:
                    js.append(f"tl.fromTo('#{inner_id}-u', {{scaleX: 0}}, {{scaleX: 1, duration: 0.35, ease: 'power2.inOut', immediateRender: true}}, {r3(t0 + 0.22)});")
                js.append(f"tl.to('#{inner_id}', {{opacity: 0, duration: 0.15}}, {r3(max(t0 + 0.3, t1 - 0.15))});")
                continue
            body.append(f'<div {clip} style="position:absolute;inset:0"><div class="slam" style="top:{it.get("y", 400)}px"><span id="{inner_id}" style="font-size:{size}px">{E(it["text"])}</span></div></div>')
            js.append(f"tl.fromTo('#{inner_id}', {{scale: 2.2, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.32, ease: 'back.out(1.5)', immediateRender: true}}, {t0});")
            shakes.append(t0 + 0.2)
        elif ty == "stamp":
            body.append(f'<div {clip} style="position:absolute;inset:0"><div id="{inner_id}" class="stamp" style="left:{it.get("x", 620)}px;top:{it.get("y", 380)}px;font-size:{it.get("size", 96)}px">{E(it["text"])}</div></div>')
            js.append(f"tl.fromTo('#{inner_id}', {{scale: 2.4, rotation: -8, opacity: 0}}, {{scale: 1, rotation: -8, opacity: 1, duration: 0.22, ease: 'power4.in', immediateRender: true}}, {t0});")
            shakes.append(t0 + 0.22)
        elif ty == "bubble":
            side = it.get("tail", "right")
            tail = f'<div class="tail" style="{"right:60px" if side == "right" else "left:60px"}"></div>'
            body.append(f'<div {clip} style="position:absolute;inset:0"><div id="{inner_id}" class="bubble" style="left:{it.get("x", 1100)}px;top:{it.get("y", 120)}px;transform-origin:{"90%" if side == "right" else "10%"} 110%">{hl(it["text"], it.get("hl"))}{tail}</div></div>')
            js.append(f"tl.fromTo('#{inner_id}', {{scale: 0.3, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.3, ease: 'back.out(1.8)', immediateRender: true}}, {t0});")
        elif ty == "source":
            body.append(f'<div {clip} style="position:absolute;inset:0"><div id="{inner_id}" class="source"><span class="k">FACT SOURCE:</span><span class="v">{E(it["domain"])}</span></div></div>')
            js.append(f"tl.fromTo('#{inner_id}', {{y: 60, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.25, ease: 'power3.out', immediateRender: true}}, {t0});")
        elif ty == "chapter":
            lines = "<br>".join(E(l) for l in it["lines"])
            body.append(f'<div {clip} style="position:absolute;inset:0"><div class="chapter"><div class="veil" id="{oid}-veil"></div><div class="card" id="{inner_id}">{lines}</div></div></div>')
            js.append(f"tl.fromTo('#{oid}-veil', {{opacity: 0}}, {{opacity: 1, duration: 0.2, immediateRender: true}}, {t0});")
            js.append(f"tl.fromTo('#{inner_id}', {{scale: 0.6, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.32, ease: 'back.out(1.6)', immediateRender: true}}, {t0 + 0.08});")
        elif ty == "number":
            size = it.get("size", 200)
            body.append(f'<div {clip} style="position:absolute;inset:0"><div id="{inner_id}" class="num" style="top:{it.get("y", 380)}px;font-size:{size}px;color:{it.get("color", "#fff")}">0</div></div>')
            js.append(f"tl.fromTo('#{inner_id}', {{scale: 0.5, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.25, ease: 'back.out(1.7)', immediateRender: true}}, {t0});")
            js.append(f"IL.Fx.count(tl, '#{inner_id}', {t0}, {it.get('count', 0.8)}, {it.get('from', 0)}, {it['to']}, {js_val({k: it[k] for k in ('prefix', 'suffix', 'decimals') if k in it})});")
        else:
            continue
        if ty not in ("chapter",):
            js.append(f"tl.to('#{inner_id}', {{opacity: 0, duration: 0.15}}, {r3(max(t0 + 0.3, t1 - 0.15))});")
    # watermark (always on, the user's own channel)
    ch = channel or "Channel"
    if wm_img:  # the channel's own branding image (logo + name pill), sized by storyboard "watermark": {"img", "h"}
        body.append(f'<div id="wm" class="clip" data-start="0" data-duration="{r3(total)}" data-track-index="9" style="position:absolute;inset:0">'
                    f'<img src="{E(wm_img["img"])}" alt="" style="position:absolute;left:{wm_img.get("left", 28)}px;bottom:{wm_img.get("bottom", 26)}px;height:{wm_img.get("h", 46)}px;width:auto;opacity:{wm_img.get("opacity", 1)}"></div>')
    else:
        body.append(f'<div id="wm" class="clip" data-start="0" data-duration="{r3(total)}" data-track-index="9" style="position:absolute;inset:0"><div class="wm"><i>{E(ch[:1].upper())}</i><span>{E(ch)}</span></div></div>')
    js.append(f"tl.set({{}}, {{}}, {r3(total)});")
    script = "\n      ".join(js)
    return f"""<template>
  <style>{OV_CSS}#root {{ --acc: {look.get('accent', '#e52521')}; }}</style>
  <div id="root" data-composition-id="overlays" data-width="1920" data-height="1080" data-layout-allow-overlap>
    {''.join(body)}
  </div>
  <script>
    (() => {{
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {script}
      window.__timelines["overlays"] = tl;
    }})();
  </script>
</template>
""", shakes


# -------------------------------------------------------------------------------------------------------- captions
CAP_CSS = """
#root { position: absolute; inset: 0; pointer-events: none; }
#root .cap { position: absolute; left: 0; right: 0; display: flex; justify-content: center; }
#root .cap .t { font-family: "Montserrat", sans-serif; font-weight: 900; font-size: SIZEpx; color: #fff; line-height: 1.1;
  -webkit-text-stroke: 5px #141824; paint-order: stroke fill; text-shadow: 0 4px 10px rgba(20,24,36,.55); letter-spacing: -.3px; white-space: nowrap; }
#root .cap .hy { background: #ffe047; color: #141824; -webkit-text-stroke: 0; text-shadow: none; padding: 0 12px; border-radius: 10px; margin: 0 4px; }
#root .cap .hr { background: #e52521; color: #fff; -webkit-text-stroke: 0; text-shadow: none; padding: 0 12px; border-radius: 10px; margin: 0 4px; }
"""


def norm(w):
    return re.sub(r"[^\w%$'.-]", "", w.lower()).strip(".")


def merge_subwords(words):
    """Glue tokenizer continuations (no leading space: '%', ',000', '.7.', '-year') onto the previous word, so captions
    read '78%', '$370,000', '2.7.', '65-year-old' instead of '78 %', '$370 ,000'. words.json itself is never changed."""
    out = []
    for w in words:
        if out and not w["w"].startswith(" ") and w["w"].strip():
            out[-1] = {**out[-1], "w": out[-1]["w"] + w["w"], "e": w["e"]}
        else:
            out.append(dict(w))
    return out


def cues_from_words(words, max_words=4, max_chars=26):
    words = merge_subwords(words)
    cues, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        txt = " ".join(x["w"].strip() for x in cur)
        nxt = words[i + 1] if i + 1 < len(words) else None
        brk = (len(cur) >= max_words or len(txt) >= max_chars or re.search(r"[.!?,;:]$", w["w"].strip())
               or (nxt and nxt["s"] - w["e"] > 0.45) or nxt is None)
        if nxt and not brk and len(txt) + 1 + len(nxt["w"].strip()) > max_chars:
            brk = True
        if brk:
            cues.append(cur)
            cur = []
    return cues


def captions_html(words, opts, source_windows, total):
    size = opts.get("size", 46)
    yellow = {norm(k) for k in opts.get("keywords", [])}
    red = {norm(k) for k in opts.get("red", [])}
    fix = {k.lower(): v for k, v in opts.get("fix", {}).items()}
    body = []
    cues = cues_from_words(words, opts.get("max_words", 4), opts.get("max_chars", 26))
    for n, cue in enumerate(cues):
        s = cue[0]["s"]
        nxt = cues[n + 1][0]["s"] if n + 1 < len(cues) else total
        e = min(nxt, cue[-1]["e"] + 0.6)
        if e - s < 0.2:
            e = s + 0.2
        parts = []
        for w in cue:
            raw = w["w"].strip()
            txt = fix.get(raw.lower(), raw)
            k = norm(raw)
            cls = "hr" if k in red else "hy" if k in yellow else ""
            parts.append(f'<span class="{cls}">{E(txt)}</span>' if cls else E(txt))
        high = any(a < e and b > s for a, b in source_windows)
        bottom = opts.get("bottom_source", 106) if high else opts.get("bottom", 58)
        body.append(f'<div id="cap-{n:04d}" class="clip cap" data-start="{r3(s)}" data-duration="{r3(e - s)}" data-track-index="{1 + n % 2}" style="bottom:{bottom}px"><span class="t">{" ".join(parts)}</span></div>')
    return f"""<template>
  <style>{CAP_CSS.replace("SIZE", str(size))}</style>
  <div id="root" data-composition-id="captions" data-width="1920" data-height="1080" data-layout-allow-caption-zone>
    {chr(10).join("    " + b for b in body)}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
    tl.set({{}}, {{}}, {r3(total)});
    window.__timelines["captions"] = tl;
  </script>
</template>
"""


# ------------------------------------------------------------------------------------------------------------ main
def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    proj = os.path.abspath(sys.argv[1])
    rng = None
    if "--range" in sys.argv:
        i = sys.argv.index("--range")
        rng = (float(sys.argv[i + 1]), float(sys.argv[i + 2]))
    sb = load(os.path.join(proj, "storyboard.json"))
    ovs = load(os.path.join(proj, "overlays.json"), [])
    copts = load(os.path.join(proj, "captions.json"), {})
    words = load(os.path.join(proj, "voice", "words.json"), [])
    shots = sorted(sb["shots"], key=lambda s: s["t0"])
    total = float(sb.get("duration", shots[-1]["t1"]))
    if rng:
        total = min(total, rng[1])
    # transition styles: whipIn = whip; transIn = true (look.transition) or a style name
    lead = sb.get("look", {}).get("transition", "whip")
    for s in shots:
        ti = "whip" if s.get("whipIn") else s.get("transIn")
        ti = lead if ti is True else ti
        if ti and ti not in TRANSITIONS:
            sys.exit(f"shot {s['id']}: transition '{ti}' is not one of {sorted(TRANSITIONS)}")
        s["_tin"] = None if ti == "cut" else ti
    whip_out = {s["id"]: False for s in shots}
    for a, b in zip(shots, shots[1:]):
        if b.get("_tin"):
            whip_out[a["id"]] = b["_tin"]
    ov_html, shakes = overlays_html([o for o in ovs if not rng or (o["t0"] < rng[1] and o["t1"] > rng[0])], sb.get("channel"), total, sb.get("watermark"), sb.get("look"))
    for t in shakes:  # slam/stamp shake goes to the shot under it
        for s in shots:
            if s["t0"] <= t < s["t1"]:
                s.setdefault("shakes", []).append(t)
    os.makedirs(os.path.join(proj, "compositions"), exist_ok=True)
    js_dir = os.path.join(proj, "assets", "js")
    os.makedirs(js_dir, exist_ok=True)
    for f in os.listdir(os.path.join(SKILL, "templates", "hyperframes", "assets", "js")):
        shutil.copy2(os.path.join(SKILL, "templates", "hyperframes", "assets", "js", f), js_dir)
    hosts = []
    global GRADE, GRADE_DARK
    GRADE = sb.get("look", {}).get("grade", GRADE)
    GRADE_DARK = sb.get("look", {}).get("grade_dark", GRADE_DARK)
    global MOTION
    MOTION = sb.get("look", {}).get("motion", MOTION)
    for s in shots:
        s["_pace"] = next((c.get("pace") for c in sb.get("chapters", []) if c["start"] <= s["t0"] < c["end"]), None)
        if rng and (s["t1"] <= rng[0] or s["t0"] >= rng[1]):
            continue
        with open(os.path.join(proj, "compositions", f"{s['id']}.html"), "w", encoding="utf-8") as f:
            f.write(shot_html(s, whip_out[s["id"]], words, sb.get("palette", {})))
        t1 = min(s["t1"], total)
        hosts.append(f'      <div id="{s["id"]}" data-composition-id="{s["id"]}" data-composition-src="compositions/{s["id"]}.html" data-start="{r3(s["t0"])}" data-duration="{r3(t1 - s["t0"])}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:1;filter:{shot_grade(s)}"></div>')
    look = sb.get("look", {})
    vig = look.get("vignette", VIGNETTE)
    if vig:
        hosts.append(f'      <div id="vignette" class="clip" data-start="0" data-duration="{r3(total)}" data-track-index="8" style="position:absolute;inset:0;z-index:2;pointer-events:none;background:radial-gradient(ellipse 75% 70% at 50% 46%, rgba(22,20,47,0) 52%, rgba(22,20,47,{vig}) 100%)"></div>')
    with open(os.path.join(proj, "compositions", "overlays.html"), "w", encoding="utf-8") as f:
        f.write(ov_html)
    src_win = [(o["t0"], o["t1"]) for o in ovs if o["type"] == "source"]
    if copts.get("enabled", True) and words:
        with open(os.path.join(proj, "compositions", "captions.html"), "w", encoding="utf-8") as f:
            f.write(captions_html([w for w in words if w["s"] < total], copts, src_win, total))
        hosts.append(f'      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{r3(total)}" data-track-index="3" data-track-kind="captions" data-width="1920" data-height="1080" style="z-index:5"></div>')
    hosts.append(f'      <div id="overlays" data-composition-id="overlays" data-composition-src="compositions/overlays.html" data-start="0" data-duration="{r3(total)}" data-track-index="2" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:4"></div>')
    audio = sb.get("audio", "assets/audio/mix.wav")
    if os.path.exists(os.path.join(proj, audio)):
        hosts.append(f'      <audio id="mix" class="clip" src="{audio}" data-start="0" data-duration="{r3(total)}" data-track-index="9" data-volume="1"></audio>')
    idx = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="assets/js/gsap.min.js"></script>
    <script src="assets/js/rig.js"></script>
    <script src="assets/js/sets.js"></script>
    <script src="assets/js/props.js"></script>
    <script src="assets/js/cam.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #f0eeed; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{r3(total)}" data-width="1920" data-height="1080" data-fps="{FPS}">
{chr(10).join(hosts)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
    with open(os.path.join(proj, "index.html"), "w", encoding="utf-8") as f:
        f.write(idx)
    print(f"built {len(hosts)} hosts, {total:.2f} s -> {proj}")


if __name__ == "__main__":
    main()
