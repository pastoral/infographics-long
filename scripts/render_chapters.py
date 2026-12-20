"""Render an infographic-long project chapter by chapter, then stitch and mux the master audio (disk-safe, resumable).

usage (from the project dir):  python -I <skill>/scripts/render_chapters.py [--only ch03] [--quality delivery] [--workers 2] [--stitch-only]

- Chapters come from storyboard.json "chapters": [{"id": "ch01", "start": 0, "end": 64.2, ...}] (contiguous, cover the film).
- Each chapter: npx hyperframes render --start/--end -> out/chapters/<id>.mp4 (skipped when it already exists: delete one to
  re-render it). A failed chapter is retried once; the log is out/chapters/<id>.log (tail it only on failure).
- Stitch: concat the chapter videos (stream copy), replace the audio with assets/audio/mix.wav (AAC 320k), +faststart
  -> out/<slug>_final.mp4. Chapter boundaries should sit on hard cuts (never inside a whip).
- TEMP/TMP point at D:/ENV/hf_temp so C: never fills; run in the background with keep-awake on (long renders die when
  the laptop sleeps). Stop any `hyperframes preview` first: renders side by side starve each other.
"""
import json
import os
import subprocess
import sys
import time

HF = os.environ.get("HF_CLI", "hyperframes@0.10.55")


def arg(n, d=None):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d


def main():
    sb = json.load(open("storyboard.json", encoding="utf-8"))
    chs = sb.get("chapters") or [{"id": "full", "start": 0, "end": sb["duration"]}]
    only = arg("--only")
    os.makedirs("out/chapters", exist_ok=True)
    tmp = os.environ.get("IL_TEMP", "D:/ENV/hf_temp")
    os.makedirs(tmp, exist_ok=True)
    env = dict(os.environ, TEMP=tmp, TMP=tmp)
    q, w = arg("--quality", "delivery"), arg("--workers", "2")
    if "--stitch-only" not in sys.argv:
        for ch in chs:
            if only and ch["id"] != only:
                continue
            outp = f"out/chapters/{ch['id']}.mp4"
            if os.path.exists(outp):
                print("skip", outp); continue
            for attempt in (1, 2):
                t0 = time.time()
                cmd = ["npx", "--yes", HF, "render", "-o", outp, "--quality", q, "-w", str(w), "--fps", "30",
                       "--start", str(ch["start"]), "--end", str(ch["end"]), "--quiet"]
                with open(f"out/chapters/{ch['id']}.log", "w", encoding="utf-8") as log:
                    r = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, env=env, shell=(os.name == "nt"))
                if r.returncode == 0 and os.path.exists(outp):
                    print(f"{ch['id']} rendered in {time.time() - t0:.0f} s"); break
                print(f"{ch['id']} attempt {attempt} failed (exit {r.returncode}); see out/chapters/{ch['id']}.log")
                if os.path.exists(outp):
                    os.remove(outp)
            else:
                sys.exit(f"chapter {ch['id']} failed twice: read its log, fix, re-run (finished chapters are kept)")
    if only:
        return
    parts = [f"out/chapters/{c['id']}.mp4" for c in chs]
    missing = [p for p in parts if not os.path.exists(p)]
    if missing:
        sys.exit(f"missing chapters: {missing}")
    with open("out/chapters/list.txt", "w") as f:
        f.writelines(f"file '{os.path.abspath(p).replace(os.sep, '/')}'\n" for p in parts)
    slug = sb.get("slug", "video")
    final = f"out/{slug}_final.mp4"
    audio = sb.get("audio", "assets/audio/mix.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "out/chapters/list.txt", "-i", audio,
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-shortest",
                    "-movflags", "+faststart", final], check=True)
    print("final:", final)


if __name__ == "__main__":
    main()
