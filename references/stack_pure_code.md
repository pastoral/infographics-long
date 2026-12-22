# Stack 1 — Pure Code (default)

HyperFrames + Remotion (charts) + Three.js (baked hero clips) + the bundled lineless SVG rig library + FFmpeg.
Deterministic, no image credits, every frame editable as JSON.

## 1. What draws what
| Need | Tool | File |
|---|---|---|
| Rooms, streets, buildings, abstract backdrops | `IL.Sets` (14 lineless sets, palette-overridable) | `templates/hyperframes/assets/js/sets.js` |
| People (12 presets, 15 poses, 8 expressions, visemes, blinks) | `IL.Rig` | `assets/js/rig.js` (read its header only) |
| Objects & icons (40 props) | `IL.Props` | `assets/js/props.js` |
| Camera, whips, shakes, counters | `IL.Cam`, `IL.Fx` | `assets/js/cam.js` |
| Pills, name/bio cards, slams, stamps, bubbles, numbers, source bar, chapter cards, watermark | `overlays.json` → generated | `scripts/build_project.py` |
| Captions | `voice/words.json` + `captions.json` → generated | `scripts/build_project.py` |
| Charts | Remotion clip → `assets/charts/*.mp4` | `scripts/render_charts.py`, `templates/remotion-chart/` |
| 3D hero (globe, isometric city/bars) | Three.js baked in GPU Chrome → `assets/hero/*.mp4` | `scripts/bake_hero.mjs`, `templates/three-hero/hero.html` |
| Anything bespoke (a map, a custom diagram) | inline SVG/HTML in a shot's `"html"` + GSAP in `"js"` | storyboard.json |

Need a set or prop the library lacks? Add it to `sets.js`/`props.js` in the **skill** (lineless, 2-tone, 200x200 box for props,
2112x1188 for sets) so every future video gets it, then rebuild. Keep the style rules: no strokes, base + one shadow tone.

## 2. storyboard.json schema (times are absolute seconds in the film)
```json
{
  "slug": "us-yields-8", "title": "If US yields hit 8%", "channel": "Money Lens", "duration": 630.0,
  "audio": "assets/audio/mix.wav",
  "palette": { "set": { "accent": "#4689b3" } },
  "chapters": [ { "id": "ch01", "title": "The auction", "start": 0, "end": 35.2, "pace": "hook", "mood": "urgent" } ],
  "shots": [
    { "id": "s001", "t0": 0.0, "t1": 2.8, "set": "bank_exterior", "setOpts": { "night": false },
      "cam": { "from": { "s": 1.0 }, "to": { "s": 1.06, "x": -30 } },
      "punches": [ { "t": 1.9, "focus": "n", "s": 1.7 } ],
      "whipIn": true,
      "cast": [ { "id": "n", "preset": "trader_f", "x": 1350, "y": 980, "h": 800, "flip": false, "pose": "idle", "expr": "neutral",
                  "poses": [ { "t": 1.2, "pose": "phone" } ], "exprs": [ { "t": 1.4, "expr": "shocked" } ],
                  "talk": [ [1.0, 2.6] ], "looks": [ { "t": 0.5, "dx": 1 } ] } ],
      "props": [ { "id": "p1", "name": "sign", "x": 1060, "y": 690, "size": 140, "pop": 1.2, "text": "CLOSED", "float": false } ],
      "video": { "src": "assets/charts/yield.mp4", "mode": "card", "start": 1.0, "x": 330, "y": 150, "w": 1260, "h": 709 },
      "plate": null, "cutouts": [],
      "html": "", "js": "", "sfx": [ { "t": 2.0, "kind": "impact" } ], "leds": true }
  ]
}
```
- Shots tile the film with no gaps (`t1` of one = `t0` of the next). Chapter boundaries sit on shot boundaries, on frame
  multiples of 1/30 s, never inside a whip.
- `cast[].x, y` = feet centre in set px (y 960-1000 for a medium shot whose floor is the frame bottom); `h` = rig box height
  (figure ≈ 0.9 h). Medium shot h 700-850, wide 300-450, ECU = punch-in with `focus` (s 1.6-1.9).
- `talk` windows make the character's mouth follow the words spoken in that window (use for speech-bubble lines and
  quoted dialogue, not for narration).
- `punches[].focus` = cast id: reframes on its head at scale `s` (counts as a cut). Without focus: `"to": {"x","y","s"}`.
- `video.mode`: `card` (white card over a dimmed scene) or `full` (full-bleed chart or hero clip). `start` = when the clip
  begins (start it ~0.2 s before the card is fully in so bars are growing on entry).
- Layer order inside a shot: set (always bottom) → static `html` / cutouts → rig + props → video card/dim (z 5-6).
  Give a custom `html` layer `z-index:7` when it must cover the cast (blackouts, flashes).
- Look: every shot is graded (light sets dimmed + saturated, dark sets lifted) and a faint vignette sits above the
  shots, so the raw editorial palette lands in the Lum/Sat targets. Override with top-level
  `"look": {"grade": "<css filter>", "grade_dark": "...", "vignette": 0.1}`, or per shot `"grade": false | "<filter>"`.
- Per-video style (VARIETY_ENGINE §5): `"look": {"transition": "slide", "emphasis": "marker", "accent": "#2457d6"}`,
  `"music": {"bpm": 84, "prog": "em_c_g_d", "tone": "warm", "transpose": -2}` (tone pulse | warm | sparse; progs in
  make_audio.py) and `"voice_pace": "calm"`. On a shot, `"transIn": true` uses the lead transition, or name another style.
- `kind`: `"map"` or `"action"` turns the textured sun-ray glow off for that shot (also automatic in chapters with
  `pace: "action"`). Glows belong to explainer/icon beats, never to maps or action beats. `setOpts.rays: true` forces it on.
- `js` runs inside the shot's script with `tl` (timeline, local seconds) and `cam` (camera layer element); `$S` is replaced
  by the shot id, `$T0` by its start time. Use `fromTo` / `tl.set` only (seek-safe).

## 3. overlays.json schema (absolute seconds)
```json
[
  { "type": "day", "t0": 32.8, "t1": 41.0, "text": "DAY 1" },
  { "type": "pill", "t0": 33.9, "t1": 41.0, "icon": "clock", "text": "12:58 pm" },
  { "type": "pill", "t0": 34.6, "t1": 41.0, "icon": "calendar", "text": "March" },
  { "type": "name", "t0": 35.2, "t1": 39.0, "role": "Bond trader", "name": "Nadia Reyes", "x": 1480, "y": 120 },
  { "type": "bio", "t0": 60.0, "t1": 63.0, "lines": ["61 years old", "Retired last June"], "x": 80, "y": 120 },
  { "type": "slam", "t0": 0.4, "t1": 3.0, "text": "NOT AT 65", "size": 150, "y": 380 },
  { "type": "stamp", "t0": 12.0, "t1": 14.0, "text": "BANKRUPT", "x": 620, "y": 380 },
  { "type": "bubble", "t0": 50.0, "t1": 53.0, "text": "Big Tech must play by our rules!", "hl": ["our rules!"], "x": 1100, "y": 120, "tail": "right" },
  { "type": "number", "t0": 81.6, "t1": 85.0, "from": 0, "to": 5.2, "decimals": 1, "suffix": "%", "y": 300, "size": 220, "count": 0.9 },
  { "type": "source", "t0": 81.6, "t1": 86.0, "domain": "treasury.gov" },
  { "type": "chapter", "t0": 30.3, "t1": 32.8, "lines": ["IT ALL STARTED WITH", "A SINGLE AUCTION"] }
]
```
Icons: calendar, pin, person, clock, count, money, chart, none. Pills stack automatically (slot = first free slot among
pills still on screen). A slam takes `"style"` to override `look.emphasis`. `bar` slams and
stamps shake the shot under them; every style gets its own SFX (`plain` is silent).

## 4. Build loop
```bash
python -I <skill>/scripts/build_project.py .                 # whole film, or --range 0 90 for a pilot
npx hyperframes@0.10.55 check --json                          # fix every error (contrast/occlusion/overflow)
npx hyperframes@0.10.55 snapshot --at 2,8,15,30,45,60         # then:
python -I <skill>/scripts/look_check.py .hyperframes/artifacts/snapshots/<id> --sheet out/look.jpg
```
Send `out/look.jpg` to a Sonnet viewer (VIEWER_BRIEFS §1) only after the numbers pass. Never hand-edit generated HTML:
edit the JSON and rebuild.

## 5. Charts and hero clips
```bash
python -I <skill>/scripts/render_charts.py charts.json         # [{"id","comp","props"}] -> assets/charts/<id>.mp4
node <skill>/scripts/bake_hero.mjs globe1 globe 4 '{"bg":"#a3c6d6"}'   # -> assets/hero/globe1.mp4 (GPU Chrome window opens)
```
Card charts are 1260x709; full charts 1920x1080 on a textured solid (`"bg"`). Hero clips: 3-6 s, hook climax / Act-2
mechanism / Act-4 climax only, in the episode palette (no neon void unless the episode is space/cyber).
