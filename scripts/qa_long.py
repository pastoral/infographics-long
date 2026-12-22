"""Deterministic QA of a rendered infographic-long video (0 LLM tokens). Streams frames, so 12-minute files are fine.

usage:  python -I scripts/qa_long.py <video.mp4> <outdir> [--sb storyboard.json] [--words voice/words.json] [--start s] [--end s]

Measures against the telemetry targets in SKILL.md and writes <outdir>/report.md (+ sheet_NNN.jpg contact sheets, one
per 30 s, 6x4 thumbnails with timecodes for a viewer agent):
  specs (1920x1080, 30 fps), loudness (-14 LUFS, <= -1 dBTP), cuts/min (detected + planned from storyboard, per chapter),
  held-frame % (0.85-1.7), Lum median (106-175), Sat median (92-140), vignette ratio (0.93-1.01), WPM (hook 175-210,
  body 166-183), black frames, frozen spans >= 12 f.
Lum = mean of the 8-bit luma (PIL "L"), Sat = mean HSV saturation (0-255) - the same definitions used to measure the
reference episodes. Calm videos: chapter pace "calm" (5-9 cuts/min) and top-level "voice_pace": "calm" (135-180 / 140-170 WPM).
Held = a frame whose mean abs difference to the previous frame at 480x270 is below HELD_T.
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

W, H = 480, 270
FPS_Q = 30
HELD_T = 0.02        # frozen frame in a CLEAN render (HyperFrames output has ~0 codec noise)
HELD_T_YT = 0.15     # the same test on a YouTube-encoded reference (its codec noise floor is 0.2-0.5); used with --reference
# Reference B (30 fps YouTube copy): held 1.0 % at 0.15, median per-frame motion 3.8 (includes codec noise).
CUT_T = 0.28         # 1 - colour-histogram intersection that counts as a cut; calibrated on a reference episode (~11-12/min)


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def run(*a):
    return subprocess.run(a, capture_output=True, text=True)


def main():
    vid, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    t_start, t_end = float(arg("--start", 0)), arg("--end")
    R = []
    pr = json.loads(run("ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration", "-of", "json", vid).stdout)
    v = next(s for s in pr["streams"] if s["codec_type"] == "video")
    num, den = map(int, v["r_frame_rate"].split("/")); fps = num / den
    dur = float(pr["format"]["duration"])
    ok_spec = v["width"] == 1920 and v["height"] == 1080 and abs(fps - 30) < 0.01
    R.append(f"{'PASS' if ok_spec else 'FAIL'} specs {v['width']}x{v['height']} @ {fps:.2f} fps, {dur:.2f} s")
    if any(s["codec_type"] == "audio" for s in pr["streams"]):
        e = run("ffmpeg", "-i", vid, "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-").stderr
        tail = e[e.rfind("Summary:"):]
        I = next((float(l.split()[1]) for l in tail.splitlines() if l.strip().startswith("I:")), -99)
        P = next((float(l.split()[1]) for l in tail.splitlines() if l.strip().startswith("Peak:")), 99)
        R.append(f"{'PASS' if -15 <= I <= -13 and P <= -0.9 else 'FAIL'} loudness {I:.1f} LUFS (target -14), true peak {P:.1f} dBTP (<= -1)")
    else:
        R.append("FAIL no audio stream")
    # stream frames
    cmd = ["ffmpeg", "-v", "error", "-ss", str(t_start)] + (["-to", str(t_end)] if t_end else []) + ["-i", vid, "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    fs = W * H * 3
    prev = None; prevh = None; diffs, hd, lums, sats, vigs, blacks = [], [], [], [], [], []
    sheet_frames = {}
    i = 0
    while True:
        b = p.stdout.read(fs)
        if len(b) < fs:
            break
        f = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        img = Image.fromarray(f)
        L = np.asarray(img.convert("L"), np.float32)
        S = np.asarray(img.convert("HSV"), np.float32)[..., 1]
        lums.append(L.mean()); sats.append(S.mean())
        q = H // 6
        corners = np.mean([L[:q, :q].mean(), L[:q, -q:].mean(), L[-q:, :q].mean(), L[-q:, -q:].mean()])
        vigs.append(corners / max(1.0, L[H // 3:2 * H // 3, W // 3:2 * W // 3].mean()))
        if L.mean() < 10:
            blacks.append(i)
        hq = (f[::2, ::2] // 32).reshape(-1, 3).astype(np.int32)
        h = np.bincount(hq[:, 0] * 64 + hq[:, 1] * 8 + hq[:, 2], minlength=512) / hq.shape[0]
        if prev is not None:
            diffs.append(np.abs(f.astype(np.int16) - prev).mean())
            hd.append(1 - np.minimum(h, prevh).sum())
        prevh = h
        prev = f.astype(np.int16)
        t = t_start + i / fps
        if int(t * 10) % 50 == 0 and int(t * 10) // 50 not in sheet_frames:  # one thumb per 5 s
            sheet_frames[int(t * 10) // 50] = (t, img.resize((320, 180)))
        i += 1
    p.wait()
    n = i; d = np.array(diffs)
    mins = n / fps / 60
    hda = np.array(hd)
    cut_idx = [k for k in range(len(hda)) if hda[k] > CUT_T and hda[k] >= hda[max(0, k - 3):k + 4].max()]
    cuts = len(cut_idx)
    held = (d < (HELD_T_YT if "--reference" in sys.argv else HELD_T)).mean() * 100 if len(d) else 0
    motion = float(np.median(d)) if len(d) else 0
    lum, sat, vig = float(np.median(lums)), float(np.median(sats)), float(np.median(vigs))
    R.append(f"{'PASS' if held <= 1.7 else ('WARN' if held < 4 else 'FAIL')} held (frozen) frames {held:.2f} % (target <= 1.7; reference 0.85-1.7)")
    R.append(f"INFO motion energy (median per-frame change) {motion:.2f}; YouTube reference ~3.8 incl. codec noise. Under 0.15 = "
             f"calm: add pans, gestures, prop motion; see out/qa/motion_by_shot.txt")
    R.append(f"{'PASS' if 106 <= lum <= 175 else 'FAIL'} Lum median {lum:.0f} (106-175; user look is +12 % over the 106-165 references)   {'PASS' if 92 <= sat <= 140 else 'FAIL'} Sat median {sat:.0f} (92-140)")
    R.append(f"{'PASS' if 0.93 <= vig <= 1.01 else 'WARN'} vignette ratio {vig:.2f} (0.93-1.01; dark set corners lower it)")
    R.append(f"INFO detected scene changes {cuts} = {cuts / max(mins, 1e-6):.1f}/min (colour-histogram jumps; same-set punch-ins are not detected; the planned count below includes them)")
    frozen, run_s = [], None
    for k, x in enumerate(d):
        if x < 0.02:
            run_s = k if run_s is None else run_s
        else:
            if run_s is not None and k - run_s >= 12:
                frozen.append((round(t_start + run_s / fps, 2), round(t_start + k / fps, 2)))
            run_s = None
    R.append(f"{'PASS' if not blacks else 'FAIL'} black frames {len(blacks)}   {'PASS' if not frozen else 'FAIL'} frozen spans >= 12 f: {frozen[:10]}")
    # planned cadence from storyboard
    sbp = arg("--sb")
    if sbp and os.path.exists(sbp):
        sb = json.load(open(sbp, encoding="utf-8"))
        shots = sb["shots"]
        cut_t = sorted([s["t0"] for s in shots[1:]] + [p["t"] for s in shots for p in s.get("punches", [])])
        R.append("\nPLANNED CUTS/MIN per chapter (shot starts + punch-ins)")
        for ch in sb.get("chapters", [{"id": "all", "start": 0, "end": sb.get("duration", shots[-1]["t1"]), "pace": "narrative"}]):
            k = sum(1 for t in cut_t if ch["start"] <= t < ch["end"])
            rate = k / max(1e-6, (ch["end"] - ch["start"]) / 60)
            lo, hi = {"calm": (5, 9), "hook": (16, 24), "action": (14, 16), "geo": (14, 16), "climax": (8, 10), "outro": (18, 24)}.get(ch.get("pace", "narrative"), (10, 13))
            R.append(f"  {'PASS' if lo <= rate <= hi + 1 else 'FAIL'} {ch['id']:<6} {ch.get('pace', 'narrative'):<9} {rate:5.1f}/min (target {lo}-{hi})")
    wp = arg("--words")
    if wp and os.path.exists(wp):
        ws = json.load(open(wp, encoding="utf-8"))
        end = ws[-1]["e"]
        wpm = lambda a, b: sum(1 for w in ws if a <= w["s"] < b) / max(1e-6, (min(b, end) - a) / 60)
        calm = bool(sbp and os.path.exists(sbp) and json.load(open(sbp, encoding="utf-8")).get("voice_pace") == "calm")
        (h0, h1), (b0, b1) = ((135, 180), (140, 170)) if calm else ((175, 210), (166, 183))
        h, bdy = wpm(0, min(30, end)), (wpm(30, end) if end > 40 else float("nan"))
        R.append(f"\n{'PASS' if h0 <= h <= h1 else 'FAIL'} hook WPM {h:.0f} ({h0}-{h1})   {'PASS' if (end <= 40 or b0 <= bdy <= b1) else 'FAIL'} body WPM {bdy:.0f} ({b0}-{b1})")
    # contact sheets: 6x4 thumbs (one per 5 s) = 2 min per sheet
    keys = sorted(sheet_frames)
    for s0 in range(0, len(keys), 24):
        S = Image.new("RGB", (320 * 6, 180 * 4), "black"); dr = ImageDraw.Draw(S)
        for j, k in enumerate(keys[s0:s0 + 24]):
            t, im = sheet_frames[k]
            x, y = (j % 6) * 320, (j // 6) * 180
            S.paste(im, (x, y)); dr.rectangle([x, y, x + 64, y + 14], fill="black"); dr.text((x + 3, y + 2), f"{int(t // 60)}:{t % 60:05.2f}", fill="yellow")
        S.save(os.path.join(out, f"sheet_{s0 // 24:03d}.jpg"), quality=82)
    np.savez(os.path.join(out, "perframe.npz"), diff=d, hd=hda, lum=np.array(lums), sat=np.array(sats))
    if sbp and len(d):  # per-shot motion so the fix list can name the calm shots
        st = float(arg("--start") or 0)
        rows = []
        for sh in json.load(open(sbp, encoding="utf-8")).get("shots", []):
            a, b = int((sh["t0"] - st) * FPS_Q), int((sh["t1"] - st) * FPS_Q)
            seg = d[max(0, a):max(0, b)]
            if len(seg):
                rows.append(f"{sh['id']:<8} {sh.get('set', 'plate'):<14} median {np.median(seg):6.3f}  frozen {100 * (seg < HELD_T).mean():5.1f} %")
        open(os.path.join(out, "motion_by_shot.txt"), "w", encoding="utf-8").write("\n".join(rows) + "\n")
    txt = "\n".join(R) + "\n"
    open(os.path.join(out, "report.md"), "w", encoding="utf-8").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
