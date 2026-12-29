"""Import a video's shots.py inside Blender, build every shot once and write plan.json: every shot with its frame range and a code hash.
blender -b --factory-startup --python-exit-code 1 -P shot_plan.py -- <workspace> <slug>
Exits with an error when the file does not import, the shots do not tile the narration or a shot fails to build."""
import hashlib
import importlib.util
import inspect
import json
import os
import re
import sys
import traceback

ws, slug = sys.argv[sys.argv.index("--") + 1:]
sys.path[:0] = [os.path.join(ws, "tools"), ws]
import shotkit  # noqa: E402,F401
from rbx.core import F  # noqa: E402

vdir = os.path.join(ws, "videos", slug)
path = os.path.join(vdir, "shots.py")
spec = importlib.util.spec_from_file_location("video_shots", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
V = mod.V
problems = V.check()
if not V.shots:
    problems.append("shots.py registers no shot")
if problems:
    print("\n".join("TIMELINE: " + p for p in problems))
    sys.exit(1)

text = open(path, encoding="utf-8").read()


def author_function(fn):
    """The function written in shots.py: the kit's @S wraps it in a lambda whose source is the same for every shot."""
    for cell in fn.__closure__ or ():
        f = cell.cell_contents
        if inspect.isfunction(f) and os.path.samefile(f.__code__.co_filename, path):
            return f
    return fn


# Build every shot once: a wrong name or argument only shows up when the shot's code runs.
broken = []
for i in sorted(V.shots):
    try:
        V.build(i, samples=1, pct=10)
    except Exception:
        broken.append(f"SHOT {i} FAILED\n" + "".join(traceback.format_exc().splitlines(True)[-4:]))
if broken:
    print("\n".join(broken[:8]))
    sys.exit(1)
sources = {i: inspect.getsource(author_function(s["fn"])) for i, s in V.shots.items()}
common = text
for src in sources.values():          # helpers and constants shared by all shots
    common = common.replace(src, "")
# A film's own places.py counts too: a change to one place re-renders only the shots that use it.
places = sys.modules.get("places")
place_src, used = {}, {i: "" for i in V.shots}
if places:
    place_src = {n: inspect.getsource(getattr(places, n)) for n in places.PLACES}
    rest = open(places.__file__, encoding="utf-8").read()
    for src in place_src.values():
        rest = rest.replace(src, "")
    shared = common
    common += rest
    for i in V.shots:
        used[i] = "".join(s for n, s in place_src.items() if re.search(rf"\b{n}\b", sources[i] + shared))
shots = []
for i in sorted(V.shots):
    s = V.shots[i]
    a, b = F(s["t0"]), F(s["t1"]) - 1
    h = hashlib.sha1(f"{common}|{sources[i]}{used[i]}|{a}|{b}|{s['t0']}|{s['t1']}".encode()).hexdigest()[:12]
    words = " ".join(w["word"] for w in V.span(s["t0"], s["t1"]))
    shots.append(dict(id=i, t0=round(s["t0"], 3), t1=round(s["t1"], 3), a=a, b=b,
                      desc=s["desc"] or re.sub(r"\s+", " ", words)[:80], words=words, hash=h))
json.dump(dict(shots=shots, frames=max(s["b"] for s in shots), end=V.end, quiet=str(getattr(mod, "QUIET", ""))),
          open(os.path.join(vdir, "plan.json"), "w", encoding="utf-8"), indent=1)
print(f"PLAN {len(shots)} shots, {shots[-1]['b']} frames")
