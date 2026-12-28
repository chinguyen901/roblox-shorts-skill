"""Kokoro narration with a time for every script word. Needs no Whisper download.
    python town/town_voice.py <slug> --model kokoro-v1.0.onnx --voices voices-v1.0.bin --ctc <folder> [--voice am_puck] [--speed 1.22]
Reads videos/<slug>/script.txt (one spoken line per row; a row "~0.6" adds a pause in seconds).
Writes audio/voice.wav and audio/words.json. --ctc is an unpacked sherpa-onnx NeMo CTC model, for example
sherpa-onnx-nemo-ctc-en-citrinet-512 from github.com/k2-fsa/sherpa-onnx/releases/tag/asr-models.
Needs: numpy soundfile kokoro-onnx sherpa-onnx, and ffmpeg."""
import argparse, difflib, json, os, re, subprocess
import numpy as np
import soundfile as sf
import sherpa_onnx
from kokoro_onnx import Kokoro

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("slug"); ap.add_argument("--model", required=True); ap.add_argument("--voices", required=True); ap.add_argument("--ctc", required=True)
ap.add_argument("--voice", default="am_puck"); ap.add_argument("--speed", type=float, default=1.22)
ap.add_argument("--gap", type=float, default=.12, help="pause between lines"); ap.add_argument("--tail", type=float, default=1.35, help="silence after the last word")
o = ap.parse_args()
d = os.path.join(WS, "videos", o.slug); a_ = os.path.join(d, "audio"); os.makedirs(a_, exist_ok=True)
rows = [l.strip() for l in open(os.path.join(d, "script.txt"), encoding="utf-8") if l.strip() and not l.startswith("#")]
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
k = Kokoro(o.model, o.voices)
rec = sherpa_onnx.OfflineRecognizer.from_nemo_ctc(os.path.join(o.ctc, "model.onnx"), os.path.join(o.ctc, "tokens.txt"), num_threads=4)


def times(x, sr, words):
    """Start time of each script word inside one spoken line; words the recogniser missed are spread between neighbours."""
    n = int(len(x) * 16000 / sr); y = np.interp(np.arange(n) * sr / 16000, np.arange(len(x)), x).astype(np.float32)
    st = rec.create_stream(); st.accept_waveform(16000, np.concatenate([np.zeros(3200, np.float32), y, np.zeros(4800, np.float32)])); rec.decode_stream(st)
    heard = []
    for t, s in zip(st.result.tokens, st.result.timestamps):
        if t.startswith((" ", "\u2581")) or not heard: heard.append([t.strip(" \u2581"), s - .2])
        else: heard[-1][0] += t
    at = [None] * len(words)
    for A, B, L in difflib.SequenceMatcher(None, [norm(w) for w in words], [norm(h[0]) for h in heard], autojunk=False).get_matching_blocks():
        for i in range(L): at[A + i] = max(0, heard[B + i][1] - .04)
    missed = [w for w, t in zip(words, at) if t is None]; at[0] = 0.0
    known = [i for i, t in enumerate(at) if t is not None]
    weight = np.cumsum([0] + [len(norm(w)) + 1 for w in words]); dur = len(x) / sr      # long words take longer
    at = np.interp(weight, [weight[i] for i in known] + [weight[-1]], [at[i] for i in known] + [dur])
    for i in range(1, len(at)):
        at[i] = max(at[i], at[i - 1] + .1)                                              # every word stays on screen
    return at, missed


out, words, t, missed = [], [], 0.0, []
for r in rows:
    if r.startswith("~"):
        g = float(r[1:]); out.append(np.zeros(int(g * 24000), np.float32)); t += g; continue
    x, sr = k.create(r, voice=o.voice, speed=o.speed, lang="en-us")
    on = np.where(np.abs(x) > .012)[0]; x = x[max(0, on[0] - 300):on[-1] + 900]
    ws = r.split(); at, m = times(x, sr, ws); missed += m
    words += [dict(word=q, start=round(t + at[i], 3), end=round(t + at[i + 1], 3)) for i, q in enumerate(ws)]
    out += [x, np.zeros(int(o.gap * sr), np.float32)]; t += len(x) / sr + int(o.gap * sr) / sr
out.append(np.zeros(int(o.tail * 24000), np.float32)); v = np.concatenate(out); v = v / np.abs(v).max() * .89
dur = len(v) / 24000; words[-1]["say_end"] = words[-1]["end"]; words[-1]["end"] = round(dur - .25, 3)     # the kit ends the film .25 s after the last word
for a, b in zip(words, words[1:]):
    if b["start"] - a["end"] < .3: a["end"] = b["start"]
raw = os.path.join(a_, "raw.wav"); sf.write(raw, v, 24000)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-ar", "48000", "-ac", "1", os.path.join(a_, "voice.wav")], check=True)
json.dump(words, open(os.path.join(a_, "words.json"), "w", encoding="utf-8"), indent=1)
print(f"{dur:.2f}s, {len(words)} words, {len(words) / dur * 60:.0f} wpm; spread between neighbours: {missed}")
print(" ".join(f"{i}:{w['word']}@{w['start']:.2f}" for i, w in enumerate(words)))
