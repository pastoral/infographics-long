# Stack 2 — Flow Hybrid

Google Flow lineless plates + cutouts + HyperFrames + Remotion + Three.js + FFmpeg. Richer illustrated backgrounds; the
SVG rig library still supplies extra characters, props and every overlay. Everything else (storyboard.json,
overlays.json, captions, charts, audio, QA, render) is identical to Stack 1 — read `stack_pure_code.md` §2-5 too.

## 1. Flow access (google-flow MCP)
- Use the MCP tools (`gflow_generate_image`, `gflow_list_projects`, `gflow_auth_status`), never shell `gflow`.
- Check `gflow_auth_status` first. Creating a new Flow project can fail: pass an existing project id from
  `gflow_list_projects`. **Confirm with the user before any credit-spending generation**; list the count and model first.
- Generate in batches per chapter; a timeout usually means UI drift (upgrade gflow-cli and restart the MCP).
- Upscale locally (Lanczos 2x) when Flow's upscaler fails.

## 2. Prompt rules (every prompt)
Style block (append verbatim):
`flat vector editorial illustration, 100% lineless, zero black outlines, crisp 2-tone cel shading (base + one darker
shadow tone), clean geometric shapes, bright editorial palette <hexes from STYLE_BIBLE §2>, soft even daylight, no
gradients, no texture, no text, no letters, no watermark, no logo`
- **Plates (backgrounds):** aspect 16:9, "empty <place>, wide shot, uncluttered negative space in the upper-left for
  pills and lower third for captions, no people".
- **Characters / props:** aspect 1:1, "single <subject>, full body, front three-quarter view, isolated on pure solid
  #FFFFFF white background, no floor shadow, no ground".
- **Pose swaps (real acting):** generate the base character first, then image-to-image with it as reference: "same
  character, same outfit, same scale and framing, only change: <pose/expression>" (2-3 swaps per character). Swaps stay
  aligned so `cutouts[].swaps` can switch them on the exact word.
- **Same-set pose swaps for plates:** "same picture, only change <X>" with the plate as reference (people inside the
  plate can then react).

## 3. Cutouts + approval gate
```bash
python -I <skill>/scripts/cutout.py assets/flow/raw assets/flow/cut --sheet out/flow_contact.jpg
```
Flood-fill with a fixed range keeps white shirts/eyes opaque (no halo). Use `--method rembg` for non-white backgrounds.
**Show `out/flow_contact.jpg` and the plate sheet to the user and wait for "approve" before assembly.**

## 4. Wiring in storyboard.json
```json
{ "id": "s014", "t0": 96.0, "t1": 101.5, "plate": "assets/flow/plates/trading_floor.png",
  "cutouts": [ { "id": "nadia", "src": "assets/flow/cut/nadia_idle.png", "x": 1320, "y": 300, "w": 520, "h": 780,
                 "swaps": [ { "t": 98.4, "src": "assets/flow/cut/nadia_phone.png" } ] } ],
  "cam": { "from": { "s": 1.0 }, "to": { "s": 1.05, "x": -40 } } }
```
Plates are drawn 2112x1188 (10 % bleed) so camera creeps never show an edge. Cutouts breathe automatically (subtle pulse);
add punch-ins and transitions exactly as in Stack 1. Mix freely: a plate background with rig characters is fine when the
palettes match.
