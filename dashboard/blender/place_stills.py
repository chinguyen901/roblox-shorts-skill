"""One picture of every place in a film's places.py, with two stand-in people, so it can be looked at before the shots.
blender -b --factory-startup --python-exit-code 1 -P place_stills.py -- <workspace> <slug>
Writes videos/<slug>/places/<name>.png and places.json. Exits with an error when a place does not build."""
import importlib.util
import json
import os
import sys
import traceback

ws, slug = sys.argv[sys.argv.index("--") + 1:]
sys.path[:0] = [os.path.join(ws, "town"), os.path.join(ws, "tools"), ws]
import shotkit  # noqa: E402,F401
import bpy  # noqa: E402
from rbx.core import Cam, reset, setup_render  # noqa: E402
from town import townie2  # noqa: E402

vdir = os.path.join(ws, "videos", slug)
spec = importlib.util.spec_from_file_location("places", os.path.join(vdir, "places.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
places = getattr(mod, "PLACES", None)
if not isinstance(places, dict) or not places:
    print('places.py needs PLACES = {"function_name": "what it shows"}')
    sys.exit(1)

out = os.path.join(vdir, "places")
os.makedirs(out, exist_ok=True)
broken = []
for name in places:
    fn = getattr(mod, name, None)
    if not callable(fn) or fn.__module__ != mod.__name__:
        broken.append(f"PLACE {name}: not a function written in places.py")
        continue
    try:
        reset()
        setup_render(1, 30, res=(540, 960), samples=8)
        fn()
        townie2(0, 0, 1, loc=(-1.5, 0, 0))
        townie2(1, 0, 1, loc=(1.6, .8, 0))
        cam = Cam()
        for t in (0, 1):
            cam.key(t, (0, -15, 6), (0, 2, 4.4), lens=26)
        sc = bpy.context.scene
        sc.render.use_motion_blur = False
        sc.frame_set(1)
        sc.render.filepath = os.path.join(out, f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print(f"PLACE {name}", flush=True)
    except Exception:
        broken.append(f"PLACE {name} FAILED\n" + "".join(traceback.format_exc().splitlines(True)[-4:]))
if broken:
    print("\n".join(broken[:8]))
    sys.exit(1)
json.dump(places, open(os.path.join(vdir, "places.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
