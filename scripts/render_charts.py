"""Render every Remotion chart a project needs (charts.json) to assets/charts/<id>.mp4 for HyperFrames.

usage (from the project dir):  python -I <skill>/scripts/render_charts.py [charts.json] [--only id]
charts.json: [{"id": "yield", "comp": "Line", "props": {...}}, ...]   comps: Bars HBars Line Donut Compare Stat
             (props per comp: see templates/remotion-chart/src/Root.tsx DEFAULTS; "mode": "card" | "full")
The Remotion workspace is shared across projects (installed once, ~250 MB): IL_REMOTION (default D:/ENV/il-remotion).
First run copies templates/remotion-chart there and runs `npm install` (ask the user once before that download).
Uses the installed Chrome (--browser-executable) so Remotion never downloads its own browser. Existing clips are skipped
unless their props changed (props hash in assets/charts/<id>.json).
Mount in storyboard.json: shot "video": {"src": "assets/charts/<id>.mp4", "mode": "card"|"full", "start": <abs s>}
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(os.path.dirname(HERE), "templates", "remotion-chart")
WS = os.environ.get("IL_REMOTION", "D:/ENV/il-remotion")
CHROME = os.environ.get("CHROME", "C:/Program Files/Google/Chrome/Application/chrome.exe")


def ensure_ws():
    os.makedirs(WS, exist_ok=True)
    for name in ("package.json", "tsconfig.json"):
        shutil.copy2(os.path.join(TPL, name), WS)
    for d in ("src", "public"):
        shutil.copytree(os.path.join(TPL, d), os.path.join(WS, d), dirs_exist_ok=True)
    if not os.path.isdir(os.path.join(WS, "node_modules", "remotion")):
        print("installing Remotion workspace in", WS)
        subprocess.run("npm install --no-audit --no-fund", cwd=WS, shell=True, check=True)


def main():
    spec = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "charts.json"
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    charts = json.load(open(spec, encoding="utf-8"))
    ensure_ws()
    os.makedirs("assets/charts", exist_ok=True)
    for c in charts:
        if only and c["id"] != only:
            continue
        out = os.path.abspath(f"assets/charts/{c['id']}.mp4")
        h = hashlib.sha1(json.dumps([c["comp"], c["props"]], sort_keys=True).encode()).hexdigest()[:12]
        meta = out[:-4] + ".json"
        if os.path.exists(out) and os.path.exists(meta) and json.load(open(meta)).get("hash") == h:
            print("skip", c["id"]); continue
        props = os.path.abspath(f"assets/charts/{c['id']}.props.json")
        json.dump(c["props"], open(props, "w", encoding="utf-8"))
        cmd = ["npx", "remotion", "render", "src/index.ts", c["comp"], out, f"--props={props}", f"--browser-executable={CHROME}",
               "--concurrency=2", "--codec=h264", "--crf=16", "--log=error"]
        r = subprocess.run(" ".join(f'"{x}"' if " " in x else x for x in cmd), cwd=WS, shell=True)
        if r.returncode:
            sys.exit(f"chart {c['id']} failed")
        json.dump({"hash": h, "comp": c["comp"]}, open(meta, "w"))
        print("rendered", out)


if __name__ == "__main__":
    main()
