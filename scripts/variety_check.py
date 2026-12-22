"""Variety gate for infographic-long: blocks a new video that is too close to an earlier one (0 LLM tokens).

usage:  python -I <skill>/scripts/variety_check.py options  [--log <file>]
        python -I <skill>/scripts/variety_check.py check    <project> --stage plan|script|build|publish [--log <file>]
        python -I <skill>/scripts/variety_check.py register <project> [--log <file>]
        python -I <skill>/scripts/variety_check.py list     [--log <file>]

Reads <project>/variety.json (schema: references/VARIETY_ENGINE.md §7) and references/variety_menu.json. Each stage also runs the
stages before it. Script text comes from voice/words.json, else voice/narration.json, else narration.txt.
Log: --log, else VIDEO_LOG, else _video_log.json beside the project folder (options/list: the default Long folder).
Exit code 0 = pass, 1 = at least one FAIL, 2 = bad input.
"""
import json
import os
import re
import sys
from datetime import date
from difflib import SequenceMatcher

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
MENU = json.load(open(os.path.join(os.path.dirname(HERE), "references", "variety_menu.json"), encoding="utf-8"))
DEFAULT_ROOT = r"E:\Projects\Claude Projects\YT\Long"
WINDOW = 5                                             # other videos that must pass before a story choice returns
STORY = ("hook", "structure", "ending")                # WINDOW-video limit
STYLE = ("transition", "emphasis", "palette")          # must differ from the previous video
PACK = ("title_style", "thumb_style", "desc_open")     # must differ from the previous video
STAGES = ("plan", "script", "build", "publish")


def die(msg):
    print("ERROR " + msg)
    sys.exit(2)


def load(p, default=None):
    if not os.path.exists(p):
        return default
    try:
        return json.load(open(p, encoding="utf-8"))
    except ValueError as e:
        die(f"{p} is not valid JSON: {e}")


def read(p):
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


def opt(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv and sys.argv.index(name) + 1 < len(sys.argv) else default


def toks(s):
    return re.findall(r"[a-z0-9%$]+", (s or "").lower().replace("'", "").replace("\u2019", ""))


def grams(s, n):
    t = toks(s)
    return {" ".join(t[i:i + n]) for i in range(len(t) - n + 1)}


def overlap(a, b, n):
    """Share of the shorter text's n-word phrases that also occur in the other text."""
    A, B = grams(a, n), grams(b, n)
    return len(A & B) / max(1, min(len(A), len(B)))


def alike(a, b):
    ta, tb = toks(a), toks(b)
    if not ta or not tb:
        return 0.0
    return max(SequenceMatcher(None, ta, tb).ratio(), len(set(ta) & set(tb)) / len(set(ta) | set(tb)))


def script_text(proj):
    w = load(os.path.join(proj, "voice", "words.json"))
    if w:
        return " ".join(x["w"].strip() for x in w)
    n = load(os.path.join(proj, "voice", "narration.json"))
    if n:
        return " ".join(x["text"] for x in n)
    return read(os.path.join(proj, "narration.txt"))


def section(md, name):
    m = re.search(rf"^## {name}[^\n]*\n(.*?)(?=^## |\Z)", md, re.S | re.M | re.I)
    return re.sub(r"<!--.*?-->", "", m.group(1), flags=re.S).strip() if m else ""


def titles(md):
    out = []
    for line in section(md, "Titles").splitlines():
        m = re.match(r"\s*(?:-|\d+\.)\s+(.*)", line)
        if m:
            t = re.sub(r"^[A-D1-9][.)]\s*", "", m.group(1).replace("*", "").strip())
            out.append(t)
    return out


def order_sig(proj):
    """Order of the loud overlays in the first 35 s and last 45 s: the 'same tricks in the same order' fingerprint."""
    sb, ovs = load(os.path.join(proj, "storyboard.json")), load(os.path.join(proj, "overlays.json"), [])
    if not sb or not ovs:
        return None
    dur = float(sb.get("duration") or max(s["t1"] for s in sb["shots"]))
    ovs = sorted(ovs, key=lambda o: o["t0"])
    keep = [o for o in ovs if o["type"] not in ("source", "pill", "day")]
    return {"open": [o["type"] for o in keep if o["t0"] < 35], "close": [o["type"] for o in keep if o["t0"] > dur - 45]}


def snapshot(proj):
    v = load(os.path.join(proj, "variety.json"))
    if v is None:
        die(f"no variety.json in {proj} (schema: references/VARIETY_ENGINE.md section 7)")
    if not v.get("slug"):
        die("variety.json needs a slug")
    md = read(os.path.join(proj, "publish.md")) or read(os.path.join(proj, "publish", "publish.md"))
    v["_script"], v["_titles"], v["_desc"], v["_md"] = script_text(proj), titles(md), section(md, "Description"), md
    v["_order"] = order_sig(proj)
    return v


def log_path(proj=None):
    p = opt("--log") or os.environ.get("VIDEO_LOG")
    if p:
        return p
    return os.path.join(os.path.dirname(os.path.abspath(proj)) if proj else DEFAULT_ROOT, "_video_log.json")


def check(proj, stage, lp):
    v = snapshot(proj)
    past = [e for e in load(lp, []) if e["slug"] != v["slug"]]
    R = []
    fail = lambda m: R.append("FAIL " + m)
    ok = lambda m: R.append("PASS " + m)
    warn = lambda m: R.append("WARN " + m)
    upto = STAGES.index(stage)

    # plan ---------------------------------------------------------------
    n0 = len(R)
    if v.get("category") not in MENU["categories"]:
        fail(f"category '{v.get('category')}' is not one of {', '.join(MENU['categories'])}")
    keys = STORY + STYLE + (PACK if upto >= 3 else ())
    for k in keys:
        if v.get(k) not in MENU[k]:
            fail(f"{k} '{v.get(k)}' is not on the menu (add it to variety_menu.json if it is new)")
    for k, what in (("angle", "our claim"), ("common_view", "what most coverage says"), ("why_ours", "what we argue differently"),
                    ("user_input", "what the user chose or added")):
        if len(toks(v.get(k))) < 4:
            fail(f"{k} is missing or too short ({what})")
    if len(toks(v.get("angle"))) >= 4 and alike(v.get("angle"), v.get("common_view")) > 0.75:
        fail("angle says the same as common_view, so it is not our own angle")
    for k in STORY:
        for ago, e in enumerate(reversed(past[-WINDOW:]), 1):
            if v.get(k) and e.get(k) == v[k]:
                fail(f"{k} '{v[k]}' was used {ago} video(s) ago in '{e['slug']}' (wait for {WINDOW} others)")
                break
    for k in STYLE + (PACK if upto >= 3 else ()):
        if past and v.get(k) and past[-1].get(k) == v[k]:
            fail(f"{k} '{v[k]}' is the same as the previous video '{past[-1]['slug']}'")
    for e in past:
        if all(v.get(k) and e.get(k) == v[k] for k in STORY):
            fail(f"hook + structure + ending together were already used in '{e['slug']}'")
        s = alike(v.get("angle"), e.get("angle"))
        if s > 0.6:
            fail(f"angle is {s:.0%} the same wording as '{e['slug']}'")
    if len(R) == n0:
        ok(f"plan: {v['hook']} / {v['structure']} / {v['ending']}, compared with {len(past)} earlier video(s)")

    # script -------------------------------------------------------------
    if upto >= 1:
        n0 = len(R)
        s = v["_script"]
        if len(toks(s)) < 100:
            fail("no script text found (voice/words.json, voice/narration.json or narration.txt)")
        else:
            t = toks(s)
            for e in past:
                if not e.get("script"):
                    continue
                pt = toks(e["script"])
                for name, a, b, n, lim in (("opening", t[:90], pt[:90], 4, .15), ("ending", t[-90:], pt[-90:], 4, .15), ("whole script", t, pt, 5, .06)):
                    r = overlap(" ".join(a), " ".join(b), n)
                    if r > lim:
                        fail(f"{name} shares {r:.0%} of its {n}-word phrases with '{e['slug']}' (limit {lim:.0%})")
            for f in sorted(os.listdir(os.path.join(proj, "sources"))) if os.path.isdir(os.path.join(proj, "sources")) else []:
                r = overlap(s, read(os.path.join(proj, "sources", f)), 6) if f.endswith((".txt", ".md")) else 0
                if r > 0.02:
                    fail(f"script repeats {r:.0%} of 6-word phrases from sources/{f}: rewrite in our own words")
            for p in ("part everyone gets wrong", "part almost everyone gets wrong", "let that sink in", "spoiler", "heres the twist", "theres a twist"):
                if f" {p} " in f" {' '.join(t)} ":
                    warn(f"stock phrase in the script: '{p}'")
            if len([x for x in R[n0:] if x.startswith("FAIL")]) == 0:
                ok(f"script: {len(t)} words, no close match")

    # build --------------------------------------------------------------
    if upto >= 2:
        n0 = len(R)
        sb = load(os.path.join(proj, "storyboard.json"))
        if not sb:
            fail("no storyboard.json")
        else:
            look = sb.get("look", {})
            lead = look.get("transition", "whip")
            used = {}
            for sh in sb["shots"]:
                k = "whip" if sh.get("whipIn") else (lead if sh.get("transIn") is True else sh.get("transIn"))
                if k:
                    used[k] = used.get(k, 0) + 1
            top = max(used, key=used.get) if used else "cut"
            if top != v.get("transition"):
                fail(f"variety.json says transition '{v.get('transition')}' but the storyboard mostly uses '{top}'")
            if len(used) > 3:
                fail(f"{len(used)} transition styles in one video ({', '.join(used)}); use at most 3")
            ovs = load(os.path.join(proj, "overlays.json"), [])
            slams = [o for o in ovs if o["type"] == "slam"]
            em = {o.get("style", look.get("emphasis", "bar")) for o in slams}
            if v.get("emphasis") == "none" and slams:
                fail(f"emphasis is 'none' but there are {len(slams)} word slams")
            elif slams and em != {v.get("emphasis")}:
                fail(f"variety.json says emphasis '{v.get('emphasis')}' but the overlays use {', '.join(sorted(em))}")
            dur = float(sb.get("duration") or max(s["t1"] for s in sb["shots"]))
            if len(slams) > max(1, dur / 45):
                warn(f"{len(slams)} word slams in {dur:.0f} s (aim for at most 1 per 45 s)")
            for e in past[-WINDOW:]:
                a, b = v["_order"], e.get("order")
                for part in ("open", "close"):
                    if a and b and len(a[part]) >= 3 and len(b[part]) >= 3 and SequenceMatcher(None, a[part], b[part]).ratio() > 0.8:
                        fail(f"{part} uses nearly the same order of on-screen effects as '{e['slug']}': {' > '.join(a[part])}")
        lic = read(os.path.join(proj, "audio", "LICENSES.md"))
        if not lic:
            fail("no audio/LICENSES.md (run make_audio.py, or list the royalty-free licences)")
        elif "UNKNOWN" in lic:
            fail("audio/LICENSES.md has a sound with an UNKNOWN licence")
        if len([x for x in R[n0:] if x.startswith("FAIL")]) == 0:
            ok("build: transitions, emphasis, effect order and sound licences")

    # publish ------------------------------------------------------------
    if upto >= 3:
        n0 = len(R)
        d = v["_desc"]
        if not v["_titles"]:
            fail("no titles found in publish.md")
        if not d:
            fail("no description found in publish.md")
        else:
            n = len(re.findall(r"\beducational\b", d, re.I))
            if not 2 <= n <= 3:
                fail(f"description says 'educational' {n} time(s); use 2-3")
            m = re.search(r"SOURCES[^\n]*\n(.*?)(?=\n\s*\n\s*\S|\Z)", d, re.S | re.I)
            if not m or not re.search(r"[\w-]+\.\w{2,}", m.group(1)):
                fail("description has no SOURCES list with links or domains")
        if re.search(r"<[^>\n]{3,}>", d) or any("<" in t for t in v["_titles"]):
            fail("publish.md still has <placeholders>")
        prose = lambda x: re.split(r"\n\s*(?:CHAPTERS|SOURCES)", x, maxsplit=1, flags=re.I)[0]
        for e in past:
            for a in v["_titles"]:
                for b in e.get("titles", []):
                    if alike(a, b) > 0.6:
                        fail(f"title '{a}' is too close to '{b}' ({e['slug']})")
            if d and e.get("desc") and overlap(prose(d), prose(e["desc"]), 4) > 0.12:
                fail(f"description wording is too close to '{e['slug']}'")
        if len([x for x in R[n0:] if x.startswith("FAIL")]) == 0:
            ok("publish: titles, description, sources and 'educational'")
    print("\n".join(R))
    bad = sum(x.startswith("FAIL") for x in R)
    print(f"\n{'BLOCKED' if bad else 'OK'}  stage {stage}: {bad} fail, {sum(x.startswith('WARN') for x in R)} warn   log: {lp}")
    return 1 if bad else 0


def register(proj, lp):
    v = snapshot(proj)
    log = load(lp, [])
    old = next((e for e in log if e["slug"] == v["slug"]), None)
    e = {k: val for k, val in v.items() if not k.startswith("_")}
    e.update(date=(old or {}).get("date", str(date.today())), titles=list(dict.fromkeys(([v["title"]] if v.get("title") else []) + v["_titles"])),
             desc=v["_desc"], script=v["_script"], order=v["_order"])
    if old:
        log[log.index(old)] = e
    else:
        log.append(e)
    tmp = lp + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=1)
    os.replace(tmp, lp)
    print(f"{'updated' if old else 'added'} '{v['slug']}'  ({len(log)} video(s) in {lp})")


def options(lp):
    log = load(lp, [])
    print(f"{len(log)} video(s) in {lp}\n")
    for k in STORY + STYLE + PACK:
        span = log[-WINDOW:] if k in STORY else log[-1:]
        busy = {e.get(k) for e in span}
        print(k.upper() + (f"  (not available now: {', '.join(sorted(b for b in busy if b))})" if any(busy) else ""))
        for name, d in MENU[k].items():
            if name not in busy:
                print(f"  {name:<18} {d}")
        print()


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    proj = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else None
    if cmd in ("check", "register") and (not proj or not os.path.isdir(proj)):
        die("give the project folder")
    if cmd == "check":
        st = opt("--stage", "plan")
        if st not in STAGES:
            die(f"--stage must be one of {', '.join(STAGES)}")
        sys.exit(check(proj, st, log_path(proj)))
    elif cmd == "register":
        register(proj, log_path(proj))
    elif cmd == "options":
        options(log_path())
    elif cmd == "list":
        for i, e in enumerate(load(log_path(), []), 1):
            print(f"{i:>3} {e.get('date', '')} {e.get('category', ''):<12} {e['slug']}: {e.get('hook')} / {e.get('structure')} / {e.get('ending')}")
    else:
        die("use options, check, register or list")


if __name__ == "__main__":
    main()
