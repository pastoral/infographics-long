---
name: infographic-long
description: Make a broadcast-grade 9-12 minute 16:9 (1920x1080, 30 fps) YouTube explainer in the lineless flat-vector editorial style - 0 px outlines, bright editorial palettes, a named-character story told through a 3-beat myth-shatter hook and 4 acts, 10-16 cuts/min, 11-frame rotational whip-zooms, top-left context pills, red kinetic word slams, quote bubbles, Remotion data charts, burned-in 3-4 word captions, a FACT SOURCE bar on cited facts and a corner watermark, plus a YouTube long-form publish kit with 3 thumbnails. Two production stacks chosen before every video - Pure Code (HyperFrames + Remotion + Three.js + the bundled lineless SVG character rig library + FFmpeg) or Flow Hybrid (Google Flow lineless plates and cutouts + HyperFrames + Remotion + Three.js + FFmpeg). Use whenever the user asks for "infographic-long", a long-form animated explainer, an Infographics-Show-style or "what if" doomsday/finance/geopolitics/tech explainer, a 10-minute YouTube cartoon explainer, or a 16:9 flat-vector documentary video, even if they only give a topic.
---

# Infographic Long — 9-12 min lineless flat-vector explainers

Built on the cartoon-3d-short workflow (phases, handoffs, never-stall, numbers-before-pixels, publish kit) with a new look,
a new story engine and a 16:9 long-form pipeline. cartoon-3d-short is a separate skill: never edit it from here.

## User rules
- **Engine:** HyperFrames assembles and renders everything. Remotion only renders chart clips; Three.js only renders
  baked hero clips. Both are mounted in HyperFrames as `<video class="clip" muted>`.
- **Format:** `1920x1080`, `30 fps`, 9-12 min, rendered chapter by chapter (`--start/--end`) and stitched with FFmpeg.
- **English only**, one narrator; every claim is a real, sourced fact (sources table at the top of `SCRIPT.md`).
  Named POV characters are fictional composites and the script says so in the description.
- **Captions ON by default**, watermark ON always, FACT SOURCE bar only while a cited fact is on screen
  (`references/STYLE_BIBLE.md` §4).
- **Every video ends with a publish kit** (`templates/publish/`): titles, description with chapter timestamps, tags,
  pinned comment, 3 thumbnails (1280x720). Never upload or post.
- **Audio:** voice -14 LUFS integrated master, true peak <= -1 dBTP, music bed ducked under speech, SFX on every
  whip, pill, slam and chart (`templates/audio/`).
- **Tiered verification:** numbers first (`scripts/look_check.py`, `scripts/qa_long.py`); a cheap model (Sonnet) views
  intermediate sheets; **Opus at medium effort only for the final audit, never max** (Agent `effort: "medium"`).
- **Never stall:** run renders, bakes and transcription in the background with keep-awake on; when a job dies or stops
  writing for over 5 min, read its log, fix and resume it yourself (chapter renders are independent). If you must
  stop, tell the user why, what is done and the exact resume command, and write the same into `HANDOFF.md` under
  `## Stopped`.
- **Reference videos are private study only:** never copy their scripts, characters or shots, and never name or imitate
  the channel's branding (no logo, no channel name in the watermark: the watermark carries the user's own channel).
- Save after every step; once the outline is approved, "just do it" through to the render.

## Stage 0 — intake (always first, before any script or asset)
Ask with AskUserQuestion (one call, up to 4 questions; skip any the user already answered):
1. **Production stack:** (1) **Pure Code** (default, recommended) — HyperFrames + Remotion + Three.js + SVG rig library +
   FFmpeg; deterministic, no image credits. (2) **Flow Hybrid** — Google Flow lineless plates + cutouts + HyperFrames +
   Remotion + Three.js + FFmpeg; richer backgrounds, needs Flow and a contact-sheet approval.
2. **Topic:** the user's topic/brief, or "pitch me 5" (5 high-CTR pitches, each with title, thumbnail idea and a
   3-beat hook — `references/STORY_ENGINE.md` §1).
3. **Story mode for Act 1:** What-if countdown (named character lives it day by day) · Thesis takedown (verdict, irony,
   numbers) · let the agent pick from the topic.
4. **Voice:** user's own VO file (best) · Kokoro TTS placeholder (`am_michael`/`bm_george`) · and the channel name for
   the watermark.
Also confirm length (default 10 min) and palette family (auto from the topic: Finance/Tech daylight, Geopolitics
tension, Space/cosmic — `references/STYLE_BIBLE.md` §2).

## Phase router — read only the active file
| Phase | Read | Exit check |
|---|---|---|
| 1 Story & script | `references/STORY_ENGINE.md` | user approves outline + beat sheet, then script |
| 2 Voice & timing | `references/PHASES.md` §2 | `voice/voice.wav` + `voice/words.json`, WPM in range |
| 3 Storyboard | `references/EDIT_GRAMMAR.md` + `references/PHASES.md` §3 | `storyboard.json` shot list, cut-rate per chapter in range |
| 4 Assets | Pure Code: `references/stack_pure_code.md` · Flow: `references/stack_flow_hybrid.md` | pilot chapter look-check passes |
| 5 Assembly | `references/PHASES.md` §5 + `references/STYLE_BIBLE.md` | `npx hyperframes check` clean, chapter snapshots pass |
| 6 Render & QA | `references/PHASES.md` §6 + `references/VIEWER_BRIEFS.md` | `qa_long.py` passes, one Opus audit |
| 7 Publish kit | `templates/publish/publish_template.md` | `publish.md` + 3 thumbnails |

**Phase isolation (token rule):** write a compact `HANDOFF.md` (< 40 lines) at each exit check. When a phase passes,
start the next phase yourself in a fresh session (`start_session`, initiation "user_asked", context "fresh": "read
HANDOFF.md and run phase N of infographic-long"); fall back to a card only if the app refuses.

## Token-budget discipline
1. Numbers before pixels: run `scripts/look_check.py` / `scripts/qa_long.py` first; never open full-size frames in the
   main thread. Send sheets (<= 4 frames, <= 1200 px) to a throwaway viewer (`references/VIEWER_BRIEFS.md`).
2. Edit only the project's `storyboard.json`, `overlays.json`, `captions.json`, `compositions/sNN_*.html` and chart
   props; read the rig/camera libraries' header comments, not their bodies.
3. Redirect render/bake logs to files; `tail` only on failure.
4. Pilot first: build and render chapter 1 (or the 0-90 s hook) and pass look-check before building the rest.

## Telemetry targets (QA thresholds — `scripts/qa_long.py` measures every one)
| Metric | Target |
|---|---|
| Outlines | 0 px lineless flat vector; 1-2 px strokes only on UI, charts, maps |
| Cut cadence | 10-13 cuts/min narrative/tech/finance · 14-16/min action/geo · hook (0-35 s) 16-24/min |
| Held frames | 0.85-1.7 % of frames (every shot always pans/zooms/moves) |
| Luminance / Sat | Lum 106-165 median, Sat 92-140 median (0-255 scale, per-chapter) |
| Vignette ratio | 0.93-1.01 (corner/centre luma) — essentially none |
| Transitions | 11-frame (0.37 s) rotational whip-zoom + blur between scene families; hard cuts within |
| VO pacing | 166-183 WPM body · 175-210 WPM in the 0-30 s hook · ~152 WPM on hero beats |
| Audio | -14 LUFS integrated, <= -1 dBTP, music ducked 8-10 LU under voice |

## Locked look (encoded in `templates/`)
- Palettes, caption/pill/slam/bubble/watermark/source-bar anatomy: `references/STYLE_BIBLE.md`.
- Characters: flat 2-tone, no outlines, round heads, dot-or-ring eyes, expression swaps, blink every 2-5 s, mouth
  visemes on voiced words, idle sway always on (`templates/rig/`).
- Camera: every shot creeps (push 2-6 % or pan 40-120 px over the shot); punch-ins 1.25-1.6x for ECU reactions;
  4-frame micro-shake on slams and stamps; whip = 5 f out (-13 deg, 1.45x, blur 18 px) + 6 f in.
- Data: Remotion chart clips on a card or a full-bleed textured solid; numbers count up on the spoken word.

## Critical readability traps
- One focal point per line of narration; dim or blur the rest. Never two text blocks competing.
- Captions sit at `bottom: 106px` while the FACT SOURCE bar shows, `bottom: 58px` otherwise; nothing important
  below y = 860 during captions.
- Pills stack top-left from `top: 40px`, 14 px apart, max 3; name/role pills go top-right next to the person.
- No paragraph text cards and no bullet lists on screen (bio cards: max 4 short bullets, 2 s+ on screen).
- Text inside 80 % title-safe; never place a pill over a face.
- Lineless means no `stroke` on characters or sets: separate shapes by value (2-tone) not by lines.
