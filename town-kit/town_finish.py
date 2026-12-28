"""One-word lower-case captions (white Montserrat with a dark outline), upscale if needed, and the final MP4.
    python town/town_finish.py <slug> [--crf 17]
Reads frames/####.png, audio/words.json and audio/mix.m4a (made by the kit's tools/mix.py --video <slug>).
Writes videos/<slug>/out/final.mp4, 1080x1920. Needs Pillow and ffmpeg."""
import argparse, json, os, re, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); WS = os.path.dirname(HERE); FPS = 30
ap = argparse.ArgumentParser(); ap.add_argument("slug"); ap.add_argument("--crf", default="17"); o = ap.parse_args()
d = os.path.join(WS, "videos", o.slug); out = os.path.join(d, "out"); os.makedirs(out, exist_ok=True)
W = json.load(open(os.path.join(d, "audio", "words.json"), encoding="utf-8")); n = int(round((W[-1]["end"] + .25) * FPS))
missing = [i for i in range(1, n + 1) if not os.path.exists(os.path.join(d, "frames", f"{i:04d}.png"))]
if missing:
    raise SystemExit(f"{len(missing)} of {n} frames are missing, first: {missing[:5]}. Run town_render.py again.")
f = ImageFont.truetype(os.path.join(HERE, "fonts", "Montserrat.ttf"), 96); f.set_variation_by_axes([800])
caps = []
for i, w in enumerate(W):
    s = w["start"] + .03 if i else 0
    e = min(w.get("say_end", w["end"]) + .35, W[i + 1]["start"] + .03 if i + 1 < len(W) else 1e9)
    caps.append((s, e, re.sub(r"[^\w'%$-]", "", w["word"]).lower()))


def layer(t):
    im = Image.new("RGBA", (1080, 220), (0, 0, 0, 0)); k = ImageDraw.Draw(im)
    k.text((543, 117), t, font=f, anchor="mm", fill=(0, 0, 0, 170), stroke_width=9, stroke_fill=(0, 0, 0, 170))
    im = im.filter(ImageFilter.GaussianBlur(4)); k = ImageDraw.Draw(im)
    k.text((540, 110), t, font=f, anchor="mm", fill="white", stroke_width=6, stroke_fill="black"); return im


C = {c[2]: layer(c[2]) for c in caps}; final = os.path.join(out, "final.mp4")
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
                      "-i", os.path.join(d, "audio", "mix.m4a"), "-c:v", "libx264", "-preset", "medium", "-crf", o.crf, "-pix_fmt", "yuv420p",
                      "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "copy", "-movflags", "+faststart", final], stdin=subprocess.PIPE)
for i in range(n):
    im = Image.open(os.path.join(d, "frames", f"{i + 1:04d}.png")).convert("RGB")
    if im.width != 1080:
        im = im.resize((1080, 1920), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 60, 2))
    t = next((c[2] for c in caps if c[0] <= i / FPS < c[1]), None)
    if t: im.paste(C[t], (0, 1225), C[t])
    p.stdin.write(im.tobytes())
p.stdin.close()
if p.wait(): raise SystemExit("ffmpeg failed")
print(f"{final}: {n} frames, {n / FPS:.2f}s")
