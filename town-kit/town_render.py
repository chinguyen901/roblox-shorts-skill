"""Render the shots of one video, frame by frame, and skip frames that already exist (safe to stop and restart).
Run from the workspace:
    blender -b --factory-startup -P town/town_render.py -- <slug> [--shots 1,3-5] [--width 1080] [--samples 16] [--fast]
    ... -- <slug> --still 1.5,12.4      single frames at these seconds, half size -> videos/<slug>/preview/
Writes videos/<slug>/frames/####.png. Delete the frames of a shot after changing it.
Without a graphics card use --width 720 --samples 6 --fast: about 5 s per frame on 4 cores. --fast drops motion blur,
depth of field and the shadows of small lamps, and uses coarser sun shadows."""
import argparse, importlib.util, os, sys, time
import bpy

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(WS, "tools"), WS]
ap = argparse.ArgumentParser()
ap.add_argument("slug"); ap.add_argument("--shots", default="all"); ap.add_argument("--width", type=int, default=1080)
ap.add_argument("--samples", type=int, default=16); ap.add_argument("--fast", action="store_true"); ap.add_argument("--still", default="")
o = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
vdir = os.path.join(WS, "videos", o.slug); out = os.path.join(vdir, "frames"); os.makedirs(out, exist_ok=True)
spec = importlib.util.spec_from_file_location("video_shots", os.path.join(vdir, "shots.py"))
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
V = mod.V
for p in V.check():
    print("TIMELINE:", p, flush=True)
ids = sorted(V.shots)
if o.shots != "all":
    want = []
    for part in o.shots.split(","):
        a, _, b = part.partition("-"); want += range(int(a), int(b or a) + 1)
    ids = [i for i in want if i in V.shots]


def build(i, width):
    V.build(i, samples=o.samples); sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = width, width * 16 // 9
    if o.fast:
        sc.render.use_motion_blur = False; sc.camera.data.dof.use_dof = False
        sc.eevee.shadow_resolution_scale = .35; sc.world.use_sun_shadow = False
        for l in bpy.data.lights:
            if l.type == "POINT": l.use_shadow = False
    return sc


if o.still:
    pv = os.path.join(vdir, "preview"); os.makedirs(pv, exist_ok=True); last = None
    for t in sorted(map(float, o.still.split(","))):
        i = next(k for k in sorted(V.shots) if V.shots[k]["t0"] <= t < V.shots[k]["t1"])
        if i != last: sc = build(i, 540); last = i
        sc.frame_set(int(round(t * sc.render.fps)) + 1); sc.render.filepath = os.path.join(pv, f"s{t:06.2f}.png")
        bpy.ops.render.render(write_still=True); print(f"STILL {t} shot {i}", flush=True)
    sys.exit()
for i in ids:
    t0 = time.time(); sc = build(i, o.width)
    n = 0
    for f in range(sc.frame_start, sc.frame_end + 1):
        p = os.path.join(out, f"{f:04d}.png")
        if os.path.exists(p):
            continue
        tmp = os.path.join(out, f"part_{i}.png")          # a stopped render never leaves a broken frame
        sc.frame_set(f); sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); os.replace(tmp, p); n += 1
    print(f"SHOT {i} frames {sc.frame_start}-{sc.frame_end}: {n} rendered, {time.time() - t0:.0f}s", flush=True)
print("RENDER DONE", flush=True)
