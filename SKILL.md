---
name: infographic-long
description: Make an original 9-12 minute 16:9 (1920x1080, 30 fps) animated YouTube explainer in a flat illustrated editorial style, where every video gets its own angle, hook, story structure, transitions, ending, title, thumbnail and description, checked against a log of earlier videos so nothing becomes a mass-produced template. Covers AI, software and consumer tech; finance, macro and real estate; geopolitics, war and national security; history, evolution and economic geography; psychology and modern relationships; and social issues. Includes Remotion data charts, burned-in captions, a FACT SOURCE bar, royalty-free sound and a publish kit with 3 thumbnails. Three stacks - Pure Code, Flow Hybrid, or Inked Cutouts (animated character and prop sheets). Use whenever the user asks for "infographic-long", a long-form animated explainer, a what-if, essay or documentary-style explainer on any of these subjects, a 10-minute YouTube cartoon explainer, or a 16:9 flat-vector documentary video, even from only a topic.
---

# Infographic Long — 9-12 min flat illustrated explainers

Built on the cartoon-3d-short workflow (phases, handoffs, never-stall, numbers-before-pixels, publish kit) with a new look,
a new story engine and a 16:9 long-form pipeline. cartoon-3d-short is a separate skill: never edit it from here.

## Originality rules (the user's; they outrank every example and default below)
Read `references/VARIETY_ENGINE.md` before proposing any idea, hook or outline.
- **Never one template:** hook, story, structure, transitions, emphasis, ending and their order vary from video to video.
  The four-act story, myth-shatter hook, whip-zoom, red slam, verdict stamp and thesis card are options, not defaults.
- **Our own angle and narrative:** offer 3 original angles and let the user pick or add their view. Never rewrite someone
  else's video or article.
- **Royalty-free music and sound effects only**, with every licence in `audio/LICENSES.md`.
- **Titles, thumbnails and descriptions** are never near-copies of earlier videos. Every description lists its sources and
  says "educational" 2-3 times in natural sentences.
- **Many subjects:** AI & tech · finance & real estate · geopolitics & war · history & geography · psychology &
  relationships · social issues. Each has its own guide in VARIETY_ENGINE §4.
- **Gate:** `scripts/variety_check.py check . --stage plan|script|build|publish` must pass at each stage, then `register`.

## What the user sends back
Read `references/REVIEW_RULES.md` before the storyboard and before the full render. In short: the place matches the sentence, charts build
gradually and match the voice, slams never cover what they comment on, people are large, no double faces, no leftover background, every
shot is checked, sources are opened before they are cited.

## User rules
- **Headless only:** never open a visible Chrome window and never run `hyperframes preview`. Check, snapshot, render and bake in the background with a log.
- **Engine:** HyperFrames assembles and renders everything. Remotion only renders chart clips; Three.js only renders
  baked hero clips. Both are mounted in HyperFrames as `<video class="clip" muted>`.
- **Format:** `1920x1080`, `30 fps`, 9-12 min, rendered chapter by chapter (`--start/--end`) and stitched with FFmpeg.
- **English only**, one narrator; every claim is a real, sourced fact (sources table at the top of `SCRIPT.md`).
  Named POV characters are fictional composites and the script says so in the description.
- **Captions ON by default**, watermark ON always (the channel's own logo image when there is one: storyboard `watermark`), FACT SOURCE bar only while a cited fact is on screen
  (`references/STYLE_BIBLE.md` §4).
- **Every video ends with a publish kit** (`templates/publish/`): titles, description with chapter timestamps, tags,
  pinned comment, 3 thumbnails (1280x720) in styles that differ from the last video. Never upload or post.
- **Audio:** voice -14 LUFS integrated master, true peak <= -1 dBTP, music bed ducked under speech, SFX where the picture
  needs them (`templates/audio/`). Royalty-free only; change the bed per video (`storyboard.music`).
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
   Remotion + Three.js + FFmpeg; richer backgrounds, needs Flow and a contact-sheet approval. (3) **Inked Cutouts** — characters and
   props cut from contact sheets the user makes, thin ink outlines, places and charts drawn in code; the richest characters, needs
   about 8-12 sheets first (`references/stack_cutouts.md`). Offer it when the user wants more detail or already has sheets.
2. **Topic:** the user's topic/brief, or "pitch me 5" (5 pitches across different categories and hook types —
   `references/STORY_ENGINE.md` §1).
3. **Angle:** run `variety_check.py options`, research the topic, then offer 3 original angles, each with its own hook,
   structure and ending (VARIETY_ENGINE §3). Ask this in a second call, after the research. If the user brings a finished
   script or voice-over, ask for their angle, record it, and flag anything that repeats an earlier video.
4. **Voice:** user's own VO file (best; ask whether it is AI-made, for the disclosure) · Kokoro TTS placeholder (`am_michael`/`bm_george`) · and the channel name,
   plus its logo or watermark image if there is one.
Also confirm length (default 10 min) and palette (from the subject, different from the last video:
`references/VARIETY_ENGINE.md` §2, `references/STYLE_BIBLE.md` §2).

## Phase router — read only the active file
| Phase | Read | Exit check |
|---|---|---|
| 1 Story & script | `references/VARIETY_ENGINE.md` + `references/STORY_ENGINE.md` | checker passes `plan`, user approves outline + beat sheet, then script passes `script` |
| 2 Voice & timing | `references/PHASES.md` §2 | `voice/voice.wav` + `voice/words.json`, WPM in range |
| 3 Storyboard | `references/REVIEW_RULES.md` + `references/EDIT_GRAMMAR.md` + `references/PHASES.md` §3 | `storyboard.json` shot list, cut-rate per chapter in range |
| 4 Assets | Pure Code: `references/stack_pure_code.md` · Flow: `references/stack_flow_hybrid.md` · Cutouts: `references/stack_cutouts.md` | pilot chapter look-check passes |
| 5 Assembly | `references/PHASES.md` §5 + `references/STYLE_BIBLE.md` | checker passes `build`, `npx hyperframes check` clean, chapter snapshots pass |
| 6 Render & QA | `references/PHASES.md` §6 + `references/VIEWER_BRIEFS.md` + `references/REVIEW_RULES.md` §4 | `qa_long.py` passes, every-shot glitch hunt clean, one Opus audit |
| 7 Publish kit | `templates/publish/publish_template.md` | `publish.md` + 3 thumbnails, checker passes `publish`, video registered |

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
| Outlines | one finish per video: **lineless** (0 px; 1-2 px only on UI, charts, maps) or **inked** (thin `#2b2633` line on everything, Inked Cutouts stack) |
| Cut cadence | 10-13 cuts/min narrative · 14-16/min action · fast hook 16-24/min · calm chapters 5-9/min |
| Held frames | 0.85-1.7 % of frames (every shot always pans/zooms/moves) |
| Luminance / Sat | Lum 106-165 median, Sat 92-140 median (0-255 scale, per-chapter) |
| Vignette ratio | 0.93-1.01 (corner/centre luma) — essentially none |
| Transitions | one lead style per video (9 on the menu), at most 2 others; hard cuts within a scene family |
| VO pacing | 166-183 WPM body · 175-210 WPM in a fast hook · ~152 WPM on hero beats · calm videos 135-180 hook / 140-170 body (`"voice_pace": "calm"`) |
| Audio | -14 LUFS integrated, <= -1 dBTP, music ducked 8-10 LU under voice |

## Locked look (encoded in `templates/`)
- Palettes, caption/pill/slam/bubble/watermark/source-bar anatomy: `references/STYLE_BIBLE.md`.
- Characters (lineless stacks): flat 2-tone, no outlines, round heads, dot-or-ring eyes, expression swaps, blink every 2-5 s, mouth
  visemes on voiced words, idle sway always on (`templates/rig/`).
- Camera: every shot creeps (push 2-6 % or pan 40-120 px over the shot); punch-ins 1.25-1.6x for ECU reactions;
  4-frame micro-shake on `bar` slams and stamps only; transitions come from `look.transition`.
- Data: Remotion chart clips on a card or a full-bleed textured solid; numbers count up on the spoken word.

## Critical readability traps
- One focal point per line of narration; dim or blur the rest. Never two text blocks competing.
- Captions sit at `bottom: 106px` while the FACT SOURCE bar shows, `bottom: 58px` otherwise; nothing important
  below y = 860 during captions.
- Pills stack top-left from `top: 40px`, 14 px apart, max 3; name/role pills go top-right next to the person.
- No paragraph text cards and no bullet lists on screen (bio cards: max 4 short bullets, 2 s+ on screen).
- Text inside 80 % title-safe; never place a pill over a face.
- In a lineless video, no `stroke` on characters or sets: separate shapes by value (2-tone) not by lines.
