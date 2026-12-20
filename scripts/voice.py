"""Voice for infographic-long: Kokoro TTS placeholder VO and/or Whisper word timings + pacing report.

usage (from the project dir):
  python -I <skill>/scripts/voice.py tts   [voice/narration.json]   -> voice/voice.wav (48 kHz mono) + voice/segments.json
  python -I <skill>/scripts/voice.py words [voice/voice.wav]        -> voice/words.json [{w,s,e}] + pacing report
  python -I <skill>/scripts/voice.py pace                           -> WPM report from existing words.json

narration.json: [{"id": "hook1", "text": "...", "speed": 1.12, "pause": 0.25, "voice": "am_michael"}, ...]
  - one entry per sentence or short paragraph; "pause" = silence after it (s). Hook lines speed ~1.15-1.25, body ~1.05-1.12,
    hero/reflection ~0.95. Re-run `pace` and adjust speeds until hook 175-210 WPM and body 166-183 WPM.
  - voices: am_michael (default, warm US male), bm_george (UK male), af_bella / af_sarah (US female), bf_emma (UK female).
Env: KOKORO_DIR (default D:/Skill/lemo-opuscar/core/tts, needs kokoro-v1.0.onnx + voices-v1.0.bin),
     HF_HOME (default D:/Skill/.cache/hf for the whisper model), WHISPER_MODEL (default small.en).
A user-supplied VO: copy it to voice/voice.wav (any format ffmpeg reads -> convert first) and run `words`.
"""
import json
import os
import subprocess
import sys
import wave

import numpy as np

KOKORO_DIR = os.environ.get("KOKORO_DIR", "D:/Skill/lemo-opuscar/core/tts")
SR_OUT = 48000


def tts(spec):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    lines = json.load(open(spec, encoding="utf-8"))
    k = Kokoro(os.path.join(KOKORO_DIR, "kokoro-v1.0.onnx"), os.path.join(KOKORO_DIR, "voices-v1.0.bin"))
    parts, segs, t = [], [], 0.0
    sr = 24000
    for L in lines:
        a, sr = k.create(L["text"], voice=L.get("voice", "am_michael"), speed=L.get("speed", 1.1), lang=L.get("lang", "en-us"))
        nz = np.where(np.abs(a) > np.abs(a).max() * 0.02)[0]
        if len(nz):
            a = a[max(0, nz[0] - int(0.02 * sr)): nz[-1] + int(0.06 * sr)]
        segs.append({"id": L["id"], "s": round(t, 3), "e": round(t + len(a) / sr, 3), "text": L["text"]})
        parts += [a, np.zeros(int(L.get("pause", 0.22) * sr), np.float32)]
        t += len(a) / sr + L.get("pause", 0.22)
        print(f"{L['id']:>8} {len(a) / sr:6.2f} s  {L['text'][:70]}")
    y = np.concatenate(parts).astype(np.float32)
    os.makedirs("voice", exist_ok=True)
    tmp = "voice/_tts24k.wav"
    sf.write(tmp, y, sr)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-ar", str(SR_OUT), "-ac", "1", "voice/voice.wav"], check=True)
    os.remove(tmp)
    json.dump(segs, open("voice/segments.json", "w", encoding="utf-8"), indent=1)
    print(f"voice/voice.wav {t:.2f} s")


def words(wav):
    os.environ.setdefault("HF_HOME", "D:/Skill/.cache/hf")
    from faster_whisper import WhisperModel
    tmp = "voice/_16k.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", tmp], check=True)
    with wave.open(tmp) as wf:  # numpy input: faster-whisper's own av decoding crashes on this machine
        a = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    os.remove(tmp)
    prompt = None
    if os.path.exists("voice/narration.json"):  # bias spelling toward the script
        prompt = " ".join(L["text"] for L in json.load(open("voice/narration.json", encoding="utf-8")))[:800]
    m = WhisperModel(os.environ.get("WHISPER_MODEL", "small.en"), device="cpu", compute_type="int8")
    segs, _ = m.transcribe(a, word_timestamps=True, vad_filter=False, initial_prompt=prompt, beam_size=5)
    out = []
    for s in segs:
        for w in s.words:
            out.append({"w": w.word, "s": round(w.start, 3), "e": round(w.end, 3)})
    json.dump(out, open("voice/words.json", "w", encoding="utf-8"), indent=0)
    print(f"voice/words.json {len(out)} words")
    pace(out)


def pace(ws=None):
    ws = ws or json.load(open("voice/words.json", encoding="utf-8"))
    if not ws:
        return
    end = ws[-1]["e"]
    def wpm(a, b):
        n = sum(1 for w in ws if a <= w["s"] < b)
        return n / max(1e-6, (min(b, end) - a) / 60)
    hook = wpm(0, min(30, end))
    body = wpm(30, end) if end > 40 else float("nan")
    print(f"PACE hook 0-30 s: {hook:.0f} WPM (target 175-210) | body: {body:.0f} WPM (target 166-183) | total {len(ws)} words, {end:.1f} s")
    for k in range(0, int(end), 60):
        print(f"  {k // 60:02d}:00-{k // 60:02d}:59  {wpm(k, k + 60):.0f} WPM")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "tts":
        tts(sys.argv[2] if len(sys.argv) > 2 else "voice/narration.json")
    elif cmd == "words":
        words(sys.argv[2] if len(sys.argv) > 2 else "voice/voice.wav")
    elif cmd == "pace":
        pace()
    else:
        sys.exit(__doc__)
