# infographic-long

A Claude Code skill that makes 9-12 minute, 1920x1080 @ 30 fps YouTube explainers in a flat illustrated editorial
style (lineless or thin ink outlines). Every video gets its own angle, hook, structure, transitions and ending, checked against a log of earlier videos
(`references/VARIETY_ENGINE.md`). It has context pills, optional word slams, quote bubbles, Remotion data charts, burned-in captions, a FACT SOURCE bar on cited facts, a corner watermark and a publish kit.

Three stacks, chosen before every video:
1. **Pure Code** (default): HyperFrames + Remotion + Three.js + the bundled lineless SVG character rig library + FFmpeg.
2. **Flow Hybrid**: Google Flow lineless plates and cutouts + HyperFrames + Remotion + Three.js + FFmpeg.
3. **Inked Cutouts**: characters and props cut from contact sheets, animated in HyperFrames over places and charts drawn in code.

Start: `SKILL.md`. Layout:
```
SKILL.md                      rules, intake, telemetry, phase router
references/                   VARIETY_ENGINE + variety_menu.json (read first), STYLE_BIBLE, STORY_ENGINE, EDIT_GRAMMAR, PHASES, stack_pure_code, stack_flow_hybrid, stack_cutouts, REVIEW_RULES (what the user sends back), VIEWER_BRIEFS
templates/hyperframes/assets/js/   rig.js (characters), sets.js (backgrounds), props.js (icons), cam.js (camera/fx), gsap.min.js
templates/remotion-chart/     Remotion chart clips (Bars, HBars, Line, Donut, Compare, Stat) + Montserrat (OFL)
templates/three-hero/         Three.js toon hero scenes (globe, iso_city, iso_bars)
templates/audio/make_audio.py procedural SFX + music bed + ducking + -14 LUFS master
templates/publish/            publish_template.md + thumbs.py (3 x 1280x720) + thumb_stickers.py (clean sticker cutouts)
templates/cutout/             cutlib.py (animated cutouts), scenekit.py (scene + chart helpers), bgs.py (places), sheet_prompts.md
scripts/                      build_project.py, voice.py, render_charts.py, bake_hero.mjs, look_check.py, qa_long.py,
                              render_chapters.py, cutout.py, sheet_cut.py (contact sheets -> cutouts), review_sheets.py (every shot),
                              variety_check.py (no-repeat gate + video log)
```
Requirements: Node 20+, `npx hyperframes@0.10.55`, Python 3.10+ with numpy, scipy, pillow, opencv-python, soundfile,
faster-whisper, kokoro-onnx (TTS placeholder), rembg (optional), ffmpeg on PATH, Google Chrome.
