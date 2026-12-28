"""Synthesised sound effects and an original music bed, so a film needs no downloaded audio.
    python town/town_sounds.py                                     effects only: fills sfx/ and never replaces an existing file
    python town/town_sounds.py <slug> [--quiet 9.9-11.8,30-33]     also writes videos/<slug>/audio/music.wav
--quiet spans (seconds) replace the plucked music with a low drone, for dark or tense moments. Needs numpy and soundfile."""
import argparse, json, os
import numpy as np
import soundfile as sf

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument("slug", nargs="?"); ap.add_argument("--quiet", default=""); ap.add_argument("--bpm", type=float, default=125)
o = ap.parse_args()
SR = 48000; rng = np.random.default_rng(3); os.makedirs(os.path.join(WS, "sfx"), exist_ok=True)
T = lambda d: np.arange(int(d * SR)) / SR


def save(n, x):
    p = os.path.join(WS, "sfx", n + ".wav")
    if not os.path.exists(p): sf.write(p, (x / np.abs(x).max() * .8).astype(np.float32), SR)


# ---- effects
t=T(1.1); save('ding',sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,a,k in((1760,1,5),(2640,.6,6),(3520,.35,9),(5280,.18,14)))*np.minimum(1,t/.002))
t=T(.4); n=np.convolve(rng.normal(size=len(t)),np.ones(14)/14,'same'); save('whoosh',n*np.sin(np.pi*t/.4)**2)
t=T(.9); save('boom',np.sin(2*np.pi*(45*t+30*(1-np.exp(-t*12))/4))*np.exp(-t*5)+.15*rng.normal(size=len(t))*np.exp(-t*40))
t=T(.35); save('thud',np.sin(2*np.pi*(70*t+4*(1-np.exp(-t*25))))*np.exp(-t*14)+.1*rng.normal(size=len(t))*np.exp(-t*60))
t=T(.16); save('pop',np.sin(2*np.pi*(500*t+1500*t*t))*np.exp(-t*28))
t=T(.3); save('clink',sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,a,k in((2300,1,28),(3710,.7,34),(5900,.4,45))))
t=T(.9); f=420*np.exp(-t*3)+35; p=np.cumsum(f)/SR; save('powerdown',(np.sin(2*np.pi*p)+.4*np.sign(np.sin(2*np.pi*p))*.5)*np.minimum(1,t/.01)*np.exp(-t*1.8))
t=T(1.0); x=np.zeros(len(t))
for i,fr in enumerate((1568,1976,2349,3136,3951)):
    a=int(i*.07*SR); x[a:]+=np.sin(2*np.pi*fr*t[:len(t)-a])*np.exp(-t[:len(t)-a]*6)
save('sparkle',x)

# ---- music bed: C, Am, F, G in plucked eighth notes
if o.slug:
    ad = os.path.join(WS, "videos", o.slug, "audio")
    L = json.load(open(os.path.join(ad, "words.json"), encoding="utf-8"))[-1]["end"] + .25
    quiet = [tuple(map(float, q.split("-"))) for q in o.quiet.split(",") if q]
    m = np.zeros(int((L + 1) * SR)); b = 60 / o.bpm / 2

    def note(at, f, d=.35, a=1, k=9):
        t = T(d); s = (np.sin(2*np.pi*f*t) + .35*np.sin(4*np.pi*f*t) + .12*np.sin(8*np.pi*f*t)) * np.exp(-t*k) * np.minimum(1, t/.003) * a
        i = int(at * SR); e = min(len(m), i + len(s)); m[i:e] += s[:e - i]
    mid = lambda n: 440 * 2 ** ((n - 69) / 12)
    ch = [(60, 64, 67, 72), (57, 60, 64, 69), (65, 69, 72, 77), (67, 71, 74, 79)]; pats = [(0, 2, 1, 3, 2, 1, 3, 2), (0, 1, 2, 3, 1, 2, 3, 1)]
    for i in range(int(L / b) + 1):
        at = i * b; c = ch[(i // 8) % 4]
        if any(x <= at < y for x, y in quiet): continue
        note(at, mid(c[pats[(i // 32) % 2][i % 8]] + 12), a=.5)
        if i % 4 == 0: note(at, mid(c[0] - 24), .5, 1.0, 5)
        if i % 2:
            t = T(.05); s = rng.normal(size=len(t)) * np.exp(-t * 90) * .18; q = int(at * SR); m[q:q + len(s)] += s
    for x, y in quiet:
        t = T(y - x); q = int(x * SR); e = min(len(m), q + len(t)); env = np.minimum(1, np.minimum(t, y - x - t) / .4)
        m[q:e] += (.35 * (np.sin(2*np.pi*55*t) + .5*np.sin(2*np.pi*82.4*t)) * env)[:e - q]
    sf.write(os.path.join(ad, "music.wav"), (m / np.abs(m).max() * .8).astype(np.float32), SR)
    print(f"music.wav {L:.1f}s")
