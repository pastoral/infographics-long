# Phases — infographic-long

Project folder (default `E:\Projects\Claude Projects\YT\Long\<slug>\`, or where the user says):
```
variety.json  SCRIPT.md  HANDOFF.md  storyboard.json  overlays.json  captions.json  charts.json  thumbs.json  publish.md
voice/ (narration.json, voice.wav, words.json)   assets/ (js, audio, charts, hero, flow)   compositions/ (generated)
audio/ (stems, cues.md)   out/ (chapters, qa, final)   thumbs/
```
Each phase ends by updating `HANDOFF.md` (< 40 lines: topic, stack, duration, chapter table, what is done, next step,
open issues) and starting the next phase in a fresh session (SKILL.md "Phase isolation").

## §1 Story & script (read VARIETY_ENGINE.md, then STORY_ENGINE.md)
0. `variety_check.py options` shows which hooks, structures and endings are free.
1. Research: 15-40 real, dated facts with sources (web search). Put them in the `SCRIPT.md` sources table first.
   Save the text of any article or transcript used as `sources/<name>.txt`; the checker compares our script with it.
2. Angle gate (VARIETY_ENGINE §3): offer 3 original angles, record the user's choice in `variety.json`, pass
   `variety_check.py check . --stage plan`. Then outline: chosen hook, structure and ending, 6-10 chapters with titles, cast.
3. Beat sheet (STORY_ENGINE §7). **User approves outline + beat sheet**, then write the full narration (word budget
   ≈ 175 × minutes). Pass `check . --stage script`. Second approval of the narration, then "just do it".

## §2 Voice & timing
1. User VO: convert to `voice/voice.wav` (48 kHz mono). TTS: write `voice/narration.json` (one entry per sentence; hook
   speed 1.15-1.25, body 1.05-1.12, hero 0.95) and run `python -I <skill>/scripts/voice.py tts`.
2. `python -I <skill>/scripts/voice.py words` -> `voice/words.json` + pacing report. Adjust speeds/pauses until the hook is
   175-210 WPM and the body 166-183 WPM. Hand-fix misspelled names in words.json (captions read it).
3. Lock `duration` = voice length + 1.5 s tail (rounded to a frame).

## §3 Storyboard (read REVIEW_RULES.md §1-3, then EDIT_GRAMMAR.md)
1. One shot per sentence or clause; set `t0` 0-3 frames before the first word of the line it illustrates.
2. Hit the cut-rate table per chapter (hook 16-24/min, explaining 10-13, action/geo 14-16, climax 8-10, outro 18-24);
   punch-ins count; these paces are examples, `calm` is 5-9). Use the lead transition between scene families (max one per 8-10 s).
3. Every abstract line gets a literal visual metaphor; every number gets a pill, number slam or chart.
4. Write `storyboard.json`, `overlays.json`, `charts.json`. Set `look.transition`, `look.emphasis`, `look.accent` and
   `music` from `variety.json`. Plan a change every 45-90 s.

## §4 Assets
- Pure Code: build; add any missing set/prop to the library; render charts; bake hero clips (stack_pure_code.md).
- Flow Hybrid: generate plates/cutouts per chapter, run cutout.py, **contact-sheet approval** (stack_flow_hybrid.md).
- Inked Cutouts: write sheet prompts, get the sheets, `sheet_cut.py` scan → cut → patches, build scenes (stack_cutouts.md).
- **Pilot gate:** build `--range 0 <end of chapter 1>`, render it, run `qa_long.py` on it and show the user before
  building the rest.

## §5 Assembly
1. `python -I <skill>/scripts/build_project.py .` → `npx hyperframes@0.10.55 check --json` → fix every error.
2. `python -I <skill>/templates/audio/make_audio.py` (or `--music <royalty-free.wav> --music-license "<title, author, licence, url>"`) → `assets/audio/mix.wav`, rebuild so
   index.html mounts it.
3. Snapshot 6-10 moments per chapter, `look_check.py`, Sonnet viewer on the sheet (VIEWER_BRIEFS §1). Max 2 fix rounds.
4. `variety_check.py check . --stage build` must pass before the full render.

## §6 Render & QA
1. Stop any preview. In the background with keep-awake: `python -I <skill>/scripts/render_chapters.py` (resumable; a
   finished chapter is kept). Watch `out/chapters/*.log` sizes; if a render stops writing for > 5 min, kill it, read the
   log, fix, re-run (never-stall rule).
2. `python -I <skill>/scripts/qa_long.py out/<slug>_final.mp4 out/qa --sb storyboard.json --words voice/words.json`.
   Fix every FAIL (cadence → storyboard; held % → creeps/idle; Lum/Sat → palette; loudness → mix).
3. **Glitch hunt, every shot:** `python -I <skill>/scripts/review_sheets.py out/<slug>_final.mp4 out/qa/all`, then a viewer per 3-4 sheets
   (VIEWER_BRIEFS §3). Fix, re-render only those chapters, and check the fixed shots in the new stitched file.
4. One Final Auditor (Opus, medium effort) on `out/qa/report.md` + 3 sheets (VIEWER_BRIEFS §2). Fix the top defects.

## §7 Publish kit
1. Caption-free frames for thumbnails (captions.json `"enabled": false`, rebuild, snapshot, re-enable).
2. `python -I <skill>/templates/publish/thumbs.py thumbs.json` → 3 thumbnails + preview (layouts from the chosen `thumb_style`).
   Built from cutouts, or the frames look soft? Use `templates/publish/thumb_stickers.py spec.json` (denoise, contrast, sticker outline).
3. Fill `publish.md` from `templates/publish/publish_template.md` (chapters from storyboard.json, sources from SCRIPT.md, each one opened
   and checked).
4. `variety_check.py check . --stage publish`, fix every FAIL, then `variety_check.py register .`.
5. Report to the user: final MP4 path, duration, QA summary, thumbnails, publish.md. Never upload.
