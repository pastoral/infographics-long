"""Sound for infographic-long: procedural SFX on every visual event + a generated music bed + ducking + -14 LUFS master.

usage (from the project dir):  python -I <skill>/templates/audio/make_audio.py [--music path.wav] [--no-music]
Inputs : voice/voice.wav, voice/words.json, storyboard.json, overlays.json
Output : assets/audio/mix.wav (48 kHz stereo, exactly storyboard duration), audio/cues.md (every SFX event), stems in audio/
Events (automatic):
  whipIn shot        -> whoosh (starts 5 f before the cut)        pill/day/name/bio -> soft pop
  slam / stamp       -> impact (+ short riser 0.6 s before slam)  bubble            -> bubble pop
  number             -> ticks while counting + ding at the end    source            -> tiny click
  chapter            -> riser into it + low chime                  prop with "pop"   -> pop (pitch by size)
  video (chart card) -> swish                                       storyboard "sfx": [{"t":12.3,"kind":"impact"}] -> extra
Music: --music uses your licensed track (looped/trimmed); otherwise a generated minor-key pulse bed whose intensity follows
storyboard chapters[].mood ("calm" | "tense" | "urgent" | "reflect"). Music sits ~10 LU under the voice and ducks 6 dB
while words are spoken. Master: ffmpeg loudnorm two-pass to -14 LUFS, true peak -1 dBTP.
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

SR = 48000
rng = np.random.default_rng(7)


def ns(t):
    return int(round(t * SR))


def env(n, a=0.005, r=0.2):
    e = np.ones(n)
    na, nr = min(n, ns(a)), min(n, ns(r))
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e


def lp(x, fc):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, min(fc, SR / 2 - 100) / (SR / 2), output="sos"), x)


def bp(x, lo, hi):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, [lo / (SR / 2), min(hi, SR / 2 - 100) / (SR / 2)], btype="band", output="sos"), x)


def noise(d):
    return rng.standard_normal(ns(d))


def whoosh(d=0.42):
    n = ns(d); x = noise(d)
    from scipy.signal import butter, sosfilt
    out = np.zeros(n); seg = 256
    for i in range(0, n, seg):
        p = i / n; fc = 400 + 5200 * np.sin(np.pi * p) ** 1.5
        sos = butter(2, [max(80, fc * 0.4) / (SR / 2), min(fc * 1.8, 20000) / (SR / 2)], btype="band", output="sos")
        out[i:i + seg] = sosfilt(sos, x[max(0, i - 2048):i + seg])[-len(out[i:i + seg]):]
    return out * np.sin(np.linspace(0, np.pi, n)) ** 2 * 0.9


def pop(f0=900, d=0.09):
    n = ns(d); t = np.arange(n) / SR
    f = f0 * np.exp(-t * 18)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, d * 0.9) * 0.55 + bp(noise(d), 2000, 6000) * env(n, 0.0005, 0.01) * 0.15


def impact(d=0.9):
    n = ns(d); t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * (55 + 60 * np.exp(-t * 14)) * t) * np.exp(-t * 4.5)
    crack = lp(noise(d), 3000) * np.exp(-t * 28)
    return (boom * 0.9 + crack * 0.5) * env(n, 0.001, 0.3)


def riser(d=0.6):
    n = ns(d); t = np.arange(n) / SR; p = t / d
    tone = np.sin(2 * np.pi * np.cumsum(200 + 900 * p ** 2) / SR) * 0.25
    return (bp(noise(d), 800, 8000) * 0.4 + tone) * p ** 2


def tick(d=0.03):
    n = ns(d); return bp(noise(d), 3000, 9000) * np.exp(-np.arange(n) / SR * 160) * 0.5


def ding(f=1320, d=0.7):
    n = ns(d); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.01 * t)) * np.exp(-t * 6) * 0.35


def chime(d=1.4):
    n = ns(d); t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((220, 2.5), (330, 3), (440, 4))) * 0.22


def click(d=0.02):
    return pop(2400, d) * 0.6


SFX = {"whoosh": (whoosh, -9), "pop": (pop, -15), "impact": (impact, -7), "riser": (riser, -14), "tick": (tick, -20), "ding": (ding, -16),
       "chime": (chime, -15), "click": (click, -20), "bubble": (lambda: pop(620, 0.12), -14), "swish": (lambda: whoosh(0.3) * 0.7, -13)}


def place(buf, x, t, gain_db, pan=0.0):
    i = ns(t)
    if i >= len(buf) or i + len(x) <= 0:
        return
    a, b = max(0, i), min(len(buf), i + len(x))
    g = 10 ** (gain_db / 20)
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    seg = x[a - i:b - i] * g
    buf[a:b, 0] += seg * l * 1.414
    buf[a:b, 1] += seg * r * 1.414


def events(sb, ovs):
    ev = []
    shots = sorted(sb["shots"], key=lambda s: s["t0"])
    for s in shots:
        if s.get("whipIn"):
            ev.append((s["t0"] - 5 / 30, "whoosh", 0))
        for p in s.get("props", []):
            if "pop" in p:
                ev.append((p["pop"], "pop", (p.get("x", 960) - 960) / 1200))
        if s.get("video"):
            ev.append((s["video"].get("start", s["t0"]) - 0.1, "swish", 0))
        for x in s.get("sfx", []):
            ev.append((x["t"], x["kind"], x.get("pan", 0)))
    for o in ovs:
        t, ty = o["t0"], o["type"]
        if ty in ("pill", "day", "name", "bio"):
            ev.append((t, "pop", -0.4 if ty in ("pill", "day") else 0.3))
        elif ty == "slam":
            ev += [(t - 0.6, "riser", 0), (t + 0.18, "impact", 0)]
        elif ty == "stamp":
            ev.append((t + 0.2, "impact", 0))
        elif ty == "bubble":
            ev.append((t, "bubble", 0.2))
        elif ty == "source":
            ev.append((t, "click", 0))
        elif ty == "chapter":
            ev += [(t - 0.6, "riser", 0), (t + 0.05, "chime", 0)]
        elif ty == "number":
            c = o.get("count", 0.8)
            ev += [(t + k * 0.06, "tick", 0) for k in range(int(c / 0.06))] + [(t + c, "ding", 0)]
    return sorted(ev)


def music_bed(dur, chapters):
    """Minor-key pulse bed: pad + 8th-note bass + soft hat; intensity per chapter mood."""
    bpm = 100; beat = 60 / bpm; n = ns(dur)
    out = np.zeros((n, 2))
    prog = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62])]  # Am F C G (midi)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    mood_of = lambda t: next((c.get("mood", "tense") for c in chapters if c["start"] <= t < c["end"]), "tense")
    LV = {"calm": (0.5, 0.4, 0.0), "tense": (0.6, 0.7, 0.25), "urgent": (0.65, 1.0, 0.5), "reflect": (0.7, 0.25, 0.0)}
    bar = 4 * beat; t = 0.0; k = 0
    while t < dur:
        root, chord = prog[k % 4]; pad_l, bass_l, hat_l = LV.get(mood_of(t), LV["tense"])
        m = min(bar, dur - t); nn = ns(m); tt = np.arange(nn) / SR
        pad = sum(np.sign(np.sin(2 * np.pi * hz(c) * tt)) * 0.3 + np.sin(2 * np.pi * hz(c + 12) * tt) * 0.4 for c in chord)
        pad = lp(pad, 900) * pad_l * 0.12 * env(nn, 0.25, 0.3)
        seg = np.zeros(nn)
        for e in range(8):
            a = ns(e * beat / 2)
            if a >= nn:
                break
            d = ns(beat / 2 * 0.8); tb = np.arange(min(d, nn - a)) / SR
            seg[a:a + len(tb)] += np.sin(2 * np.pi * hz(root - 12) * tb) * np.exp(-tb * 6) * bass_l * 0.35
            if hat_l and e % 2 == 1:
                hh = bp(rng.standard_normal(len(tb)), 7000, 14000) * np.exp(-tb * 60) * hat_l * 0.12
                seg[a:a + len(tb)] += hh
        a0 = ns(t)
        out[a0:a0 + nn, 0] += pad + seg
        out[a0:a0 + nn, 1] += pad * 0.95 + seg
        t += bar; k += 1
    return out


def lufs(path):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    tail = r[r.rfind("Summary:"):]
    for l in tail.splitlines():
        if l.strip().startswith("I:"):
            return float(l.split()[1])
    return -70.0


def main():
    sb = json.load(open("storyboard.json", encoding="utf-8"))
    ovs = json.load(open("overlays.json", encoding="utf-8")) if os.path.exists("overlays.json") else []
    words = json.load(open("voice/words.json", encoding="utf-8")) if os.path.exists("voice/words.json") else []
    dur = float(sb.get("duration", max(s["t1"] for s in sb["shots"])))
    n = ns(dur)
    os.makedirs("audio", exist_ok=True)
    os.makedirs("assets/audio", exist_ok=True)
    v, vsr = sf.read("voice/voice.wav", always_2d=True)
    if vsr != SR:
        sys.exit("voice.wav must be 48 kHz (voice.py tts writes it so; ffmpeg -ar 48000 otherwise)")
    voice = np.zeros((n, 2)); m = min(n, len(v)); voice[:m] = v[:m, :1] if v.shape[1] == 1 else v[:m, :2]
    if v.shape[1] == 1:
        voice[:m, 1] = voice[:m, 0]
    # voice to -16 LUFS-ish before the mix (master normalises later)
    sf.write("audio/stem_voice.wav", voice, SR)
    gv = 10 ** ((-16 - lufs("audio/stem_voice.wav")) / 20)
    voice *= gv
    sfx = np.zeros((n, 2)); lines = ["| t (s) | sfx |", "|---|---|"]
    for t, kind, pan in events(sb, ovs):
        fn, g = SFX[kind]
        place(sfx, fn(), t, g, pan)
        lines.append(f"| {t:.2f} | {kind} |")
    if "--no-music" in sys.argv:
        music = np.zeros((n, 2))
    elif "--music" in sys.argv:
        mp = sys.argv[sys.argv.index("--music") + 1]
        tmp = "audio/_music48.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", mp, "-t", str(dur), "-ar", str(SR), "-ac", "2", tmp], check=True)
        music, _ = sf.read(tmp, always_2d=True); music = np.pad(music, ((0, max(0, n - len(music))), (0, 0)))[:n]
    else:
        music = music_bed(dur, sb.get("chapters", []))
    sf.write("audio/stem_music.wav", music, SR)
    gm = 10 ** ((-27 - lufs("audio/stem_music.wav")) / 20) if music.any() else 0
    music *= gm
    # duck music 6 dB while words are spoken (80 ms ramps)
    duck = np.ones(n)
    for w in words:
        a, b = ns(w["s"] - 0.08), ns(w["e"] + 0.12)
        duck[max(0, a):min(n, b)] = 0.5
    from scipy.ndimage import uniform_filter1d
    duck = uniform_filter1d(duck, ns(0.08))
    music *= duck[:, None]
    mix = voice + music + sfx
    sf.write("audio/stem_sfx.wav", sfx, SR)
    sf.write("audio/_premaster.wav", mix.astype(np.float32), SR, subtype="FLOAT")
    # two-pass loudnorm -> -14 LUFS, -1 dBTP
    r = subprocess.run(["ffmpeg", "-y", "-i", "audio/_premaster.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    js = json.loads(r[r.rfind("{"):r.rfind("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
          f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,alimiter=limit=0.89:level=disabled")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "audio/_premaster.wav", "-af", af, "-ar", str(SR), "-ac", "2", "-t", str(dur), "-c:a", "pcm_s16le", "assets/audio/mix.wav"], check=True)
    os.remove("audio/_premaster.wav")
    open("audio/cues.md", "w", encoding="utf-8").write("\n".join(lines) + f"\n\nmix LUFS: {lufs('assets/audio/mix.wav'):.1f}\n")
    print(f"assets/audio/mix.wav {dur:.2f} s, {len(lines) - 2} sfx, LUFS {lufs('assets/audio/mix.wav'):.1f}")


if __name__ == "__main__":
    main()
