# Review rules — what the user has sent back before

These rules come from the user's corrections on finished renders, plus mistakes we caught on the way. Read it before the storyboard (§1-3) and again before the
full render (§4). Fix these yourself; the user should never have to report one twice. Add a line when they send a new kind of note.

## 1. The picture must match the line
- **Place = the sentence.** Hospital costs happen in or outside a hospital, a factory line in a factory, the shop owner in front of a shop. Do not reuse
  the office because it is already built. With no real place in the line, use a simple moving background (`B.plain`, `B.motion`), not a room.
- **Say it, show it.** A number the narrator speaks ("160 taxpayers") appears on screen on that word, with motion and a sound.
- **Charts tell what the voice tells**, in the same order and with the same values. If the voice names three points, the chart lands three points.
- **Only what is said.** No extra items on a receipt, list or label that the narration does not name.
- **Splits read left and right.** A fork in the road runs away from the viewer and parts sideways; it is not two lanes stacked up the screen.
- The bill, tag, letterbox or tool in the line must look whole and recognisable at phone size.

## 2. Charts and boards
- **Never an empty board.** When a chart card arrives, its first bar or line is already moving (within 0.3 s), then it keeps building gradually on the words.
- Hold a key number at least 2 s after it lands ("16.5 : 1" was cut away too soon).
- A step list or action plan: one step per shot, a big card on one side, a visual that acts it out on the other, a small progress tracker. Three crammed
  cards on one board looked "unappealing and glitchy".
- Finance charts show their assumptions, and every source bar names each source on screen.

## 3. Layout
- **A slam never covers the thing it comments on** (the equation behind "ARITHMETIC", the sum behind "$1,000,000"). Move the slam or draw it inside the
  shot (`SLAMBOX`); do not shrink the text to fit.
- One big text per moment: when an in-shot caption says it, drop the overlay slam.
- People are big: a main figure is 600-800 px tall, supporting figures 450 px or more. Small is only for a crowd or a deliberate scale joke.
- Empty scene? Add a data point or a short caption, not decoration.
- The watermark is the channel's own logo + name image: storyboard `"watermark": {"img": "...", "h": 52, "left": 26, "bottom": 22}`. Ask for it at intake.
- Flat-looking props get a second tone, a highlight, bevels and a contact shadow before the pilot is shown.

## 4. Glitch hunt (every shot, before showing the user)
Sampling a few frames missed most of these. Run `review_sheets.py` on the render (start, every ~2 s and end of every shot) and look for:
1. double faces, or a head sitting off its neck
2. background left between legs, under chairs, around feet
3. feet or wheels not touching the floor, plank or road
4. parts that come apart, or cross, when something tilts or rotates
5. stray coloured shapes, or an element visible before its cue
6. text broken by inner lines, clipped, or hidden by another element
7. a chart that is empty, or complete, on its first frame
8. a prop cropped at the frame edge, or a mark covering its own label
Then watch each chapter once in motion: stills cannot show a jump, a pop or a bad loop.

## 5. Facts and thumbnails
- **Open the source before citing it.** Never write a publication, table number or year from memory. If a page cannot be opened, say so to the user and
  mark the line in `SCRIPT.md`. When the recorded voice differs from the newest figure, tell the user and put the difference in the description.
- **Thumbnails: clean, bright, high contrast.** Enlarged cutouts go through `templates/publish/thumb_stickers.py`. Full bodies read well beside one big object.
  Faces show a strong emotion: laughing beats a polite smile. One object across the divider links a THEN / NOW split.
- Keep each approved version when changing one (`thumbs/old/`). Change only what was asked.

## 6. Working habits
- **No visible browser windows.** Check, snapshot, render and bake headless, in the background, with a log. Never `hyperframes preview`.
- Renders share one lock per user: never start two at once. To fix a chapter while another renders, build it in a copy of the project and swap the mp4 in before the stitch.
- Re-render only the changed chapters under a new `--tag`: copy the unchanged chapter mp4s into
  `out/chapters_<tag>/` first, since `render_chapters.py` skips the ones that exist. Earlier finals stay as they are.
- After a stitch, check a frame of every fixed shot in the **final** file: an old chapter was once stitched in.
- A user-supplied voice may be AI-made: ask at intake, because it decides the altered-content answer in the publish kit.
