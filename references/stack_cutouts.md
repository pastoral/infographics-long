# Stack 3 — Inked Cutouts

The user supplies (or generates) contact sheets of characters and props; we cut them out, animate them in HyperFrames and draw the
places, charts and text in code. Richest characters of the three stacks. Everything else (storyboard.json, overlays.json, captions,
audio, QA, render) is Stack 1: read `stack_pure_code.md` §2-4 too. First used on the retirement video (Dec 2026), after the user
found plain vector props "too flat".

## 1. The look
- **Thin dark ink line `#2b2633`** on everything (about 2.4 px on library sets, 3-4 px on code-drawn cards, places and bars), flat colour with
  2-3 tone soft shading. This finish replaces "0 px lineless" for the whole video. Never mix inked cutouts with lineless `IL.Rig` people.
- Bright and saturated, white cards with an ink border, no vignette. Grade used last time:
  `"look": {"grade": "brightness(0.82) saturate(2.05) contrast(1.1)", "vignette": 0}`. Cutouts and sets differ per video, so tune it with
  `look_check.py`; do not copy it blindly.
- Depth: contact shadow under every figure, light wash, slow parallax between place and people (`C.depth`, `ROOM`, `AIR`, `ENV`).
- The finish may repeat between videos (brand core). Palette, cast, places, layouts, caption plates and slam style may not
  (`VARIETY_ENGINE.md`).

## 2. Sheets
Write the prompts from `templates/cutout/sheet_prompts.md` into `refs/contact_sheet_prompts.md`, one sheet per character, props grouped by
topic. The user generates them, or use Flow after confirming credits. Ask for exactly the poses, faces and props the beat sheet names. List before generating:
every action pose, every expression, both versions of a prop that changes (whole/broken, full/empty, lit/out).
Places are **not** cut from sheets: draw them in code so the camera has bleed and the place can match the line.

## 3. Cut
```bash
python -I <skill>/scripts/sheet_cut.py scan       # numbers every part: out/cut_scan/<sheet>.jpg
#  write script/cut_names.json (format in the script header)
python -I <skill>/scripts/sheet_cut.py cut        # PNGs + manifest.json, about 10 s for 11 sheets
python -I <skill>/scripts/sheet_cut.py patches    # paper still trapped inside a cutout, in magenta
```
Look at the cutouts **on a strong colour (magenta), never on white**. Fix in `cut_names.json`, then run `cut` again:
| Seen | Fix |
|---|---|
| Paper between legs, under a chair, in a chain | `_gaps` seed box (add `"strict"` beside white cloth, glass, chrome) |
| Crumbs or a grey floor patch under a prop | `_floor` (bodies are done automatically) |
| Glow around an item | `_halo` |
| White coat, uniform or sleeve eaten away | `_keep`; if it is still missing, `scan` lost it: cut that figure with `boxes` and `_keep` |
| White figure or multi-part icon not found by `scan` | `boxes` |
Bodies with paper-coloured clothes are the usual casualty: check every nurse, doctor and chef.

## 4. Build scenes
Copy `templates/cutout/*.py` into `<project>/script/`. Write one Python function per beat that returns `out(html, js, cam=, punches=, sfx=)`
and a generator that writes the results into `storyboard.json`. Never hand-edit the generated HTML. A typical beat:
```python
def beat(sid, t0, t1, d):
    e = ENV(sid, d, B.shop_front)
    p = CH(sid, "m", "C1_hero/body_front", 620, 960, 720, d, heads=[(W("broken", t0) - t0, "C1_hero/fhead_shocked")], blink="C1_hero/fhead_tired")
    k = KIN(f"{sid}-k", "CLOSED", 300, 130, 0.5, d - 0.2, x=1300)
    return out(e[0] + p[0] + k[0], e[1] + p[1] + k[1], cam={"from": {"s": 1}, "to": {"s": 1.04}})
```
`scenekit.py`'s header lists every helper. `W("word", after)` returns film time, so subtract `t0`. Use the set `gradient` under an `ENV`.

**Traps that cost a re-render last time**
- **Faces:** swap heads only on standing bodies (`body_*`). Heads on `pose_*` / `rider_*` gave a double face; `C.char` now blocks it, so keep those name
  prefixes. Need another emotion in a pose? Ask for that pose with that face.
- **Lines that draw:** tween the `stroke-dashoffset` *attribute* (`DRAW`). The CSS property ignores `pathLength` and jumps from empty to full.
- **Bars:** grow `y` + `height` attributes (`BAR`), never `scaleY`.
- **Outlined text:** set `paint-order: stroke fill`, or Montserrat's overlapping contours look broken.
- **Custom places:** give the SVG class `il-env`; `IL.Sets.mount` deletes any extra `svg.il-set`.
- **Baked-in parts:** numbers, candles, seats or hubs painted on a prop cannot move or change. Draw the changing part in code over a clean base.
- **Moving props:** draw levers, planks and wheels in code around one pivot, and place riders relative to it so feet stay in contact at every angle.
