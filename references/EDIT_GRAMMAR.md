# Edit Grammar — infographic-long

How a beat sheet becomes a shot list (`storyboard.json`) and how shots move. 30 fps throughout.

## 1. Cut rate by section (shots, not overlays, count as cuts)
Set each chapter's `pace` from the story. Section names below are examples, not a required order.
| Section | Cuts/min | Typical shot length |
|---|---|---|
| Hook vignettes | 16-24 | 2.0-3.5 s |
| Explaining (Act 1-2) | 10-13 | 4-7 s (one shot per sentence, a punch-in inside long sentences) |
| Escalation / action / geo (Act 3) | 14-16 | 3-5 s |
| Calm (`"pace": "calm"`: psychology, history, quiet hooks) | 5-9 | 7-12 s with real movement inside the shot |
| Climax / reflection (Act 4) | 8-10 | 6-8 s, slower moves |
| Outro recap | 18-24 | 2-3 s |
A punch-in (instant 1.3-1.6x reframe on the same set) counts as a cut and is the cheapest way to hit the rate.

## 2. Shot families and when to use them
| Family | Use for | Camera |
|---|---|---|
| Establishing wide | new place/day/institution | slow push 3-5 % or lateral pan 60-120 px |
| Medium 2-3 shot | characters talking, doing | creep 2-3 %, punch-in to ECU on the emotional word |
| ECU reaction | shock, worry, anger beats | 1.5-1.8x on the face, 4-frame shake on the hit word |
| Insert | phone, screen, document, money, hand | push 6-10 % (faster) |
| Isometric set piece | systems, industries, supply chains | diagonal pan along the flow |
| Abstract icon scene | numbers, money flows, % paths, flags | icons pop in on words; slow drift |
| Map | geography, spread, routes | zoom 1x→3-5x to the place, glow region, arcs |
| Chart | any data, trend, ratio, comparison | card scales in 0.92→1, chart grows on entry |
| Split screen | contrasts (us vs them, before/after) | each half creeps opposite directions |
| Chapter card | act/chapter openers | blur the previous frame, card pops |

## 3. Transitions (choose by what changes)
**One lead style per video, different from the last video** (`look.transition`: whip, slide, rise, zoom_through, pull_back, dip,
iris, wipe or cut). Mark a shot `"transIn": true` for the lead style or `"transIn": "dip"` for another; at most 3 styles in total.
`"whipIn": true` still means the whip. The numbered list explains when a move helps; where it says whip, read "the lead style".
1. **Hard cut** — same scene family, same place, or punch-in. Default.
2. **11-frame rotational whip-zoom + blur (0.37 s)** — when `whip` is chosen, between scene families or places: outgoing 5 f
   (`rotate -13deg, scale 1.45, blur 18px`, `power3.in`) + incoming 6 f (`+11deg, scale 1.38, blur 16px → 0`,
   `power4.out`) + whoosh SFX. `Cam.whipOut(tl, sel, tEnd)` / `Cam.whipIn(tl, sel, tStart)`.
3. **Push-through** — camera keeps pushing into an object (screen, window, vault) and the next scene starts inside it
   (8-12 f scale-through). Use 1-2 per chapter.
4. **Chapter-card blur** — previous frame blurs 12 px and dims 30 %, card pops, then whip into the chapter.
Max one whip per 8-10 s; never whip twice in a row.

## 4. Movement rules (keep held frames at 0.85-1.7 %)
- Every shot creeps from frame 1 to its last frame (`Cam.creep`), linear or `sine.inOut`; never a static hold >= 4 f.
- Characters always idle (breathe 1.2 % scale, sway ±1°), blink every 2-5 s (4 f), and talk with visemes while
  their own lines play.
- Props alive: blinking LEDs, ticking clocks, rising/falling arrows, floating `$`/`%`, sweat drops, phone buzz.
- **"Camera noticing" delay:** land a reframe 0.3 s after the thing pops in, not before.
- Shake: 4 frames, ±6-10 px, sign flips each frame, on slams/stamps/impacts only.

## 5. Word sync
All timings come from `voice/words.json`: a pop, slam, counter end, stamp or expression change lands 0-3 frames
before its word starts. Pills appear on the noun they name; numbers finish counting on the number's word.

## 6. Overlay density
- At most one big overlay (slam, bubble, chart, stamp) at a time; pills may coexist with one.
- Pills persist for the scene they describe and clear on the next place/time change.
- FACT SOURCE bar: on while the cited claim is spoken and its visual is on screen (2-6 s), then off.

## Literal staging (pilot audit lessons)
The first pilot scored 6.4/10 mainly because lines were *illustrated*, not *acted out*. Before writing a shot, underline
the concrete nouns and verbs of its narration line; the frame must show them happening.
- "a hospital can't fix a broken scanner" → scanner prop with ERROR screen + bed + doctor shrugging, not a generic monitor.
- "prices double overnight" → price tag $799 pops, then a red $1,598 tag slams in with a shake, not just an arrow.
- "power knocked out to chip factories" → fab buildings + pylon + spark + lights-off veil + GRID FAILURE stamp, not
  a server aisle (wrong object = wrong metaphor).
- "a car needs more than a thousand chips" → a burst of 12-60 chips around the car while the number counts up.
- "goes silent" → lights-off veil (a z-index 4 dark div faded in on the word) + CLOSED sign.
Rules: no "backdrop + one icon" shot longer than 2 s (add a second action, a counter or a punch-in); every abstract
noun gets a prop from `IL.Props.names` or a new library prop; reuse a callback object later (the chip, the pylon).
Read `out/qa/motion_by_shot.txt`: any shot under 0.08 median motion needs a pan, a gesture or a moving prop.

## Pitfalls
- On Windows always open project JSON with `encoding="utf-8"` (a bare `open()` turns "×" into "Ã—").
- Custom `html` layers: `z-index:4` sits above the set and props but under cards (5-6); `7` covers everything.
