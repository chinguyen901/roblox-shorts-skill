""""In this town…" Shorts: roblox-story-kit + town-kit, 9:16, 30 fps."""
import os
import re
import shutil
from pathlib import Path

import util
from engine import Failed, Stage
from pipelines import common, policy

ID, DIR, LABEL = "town", "videos", "Town 9:16"
SIZE = (1080, 1920)
FRAME = "{:04d}.png"
WORDS_PER_SECOND = 4.4          # measured: 558 words came out as 123 s with am_puck at speed 1.22
QUALITY = {"draft": ["--width", "720", "--samples", "6", "--fast"], "final": []}


def ws():
    return Path(util.config()["workspace"])


def sync_town():
    shutil.copytree(util.SKILL / "town-kit", ws() / "town", dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))


def blender(script, *args):
    b = util.blender()
    if not b:
        raise Failed("Không tìm thấy Blender")
    return [b, "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(script), "--", *map(str, args)]


def kit_py(*args):
    return [util.config()["kit_python"], *map(str, args)]


def plan(p):
    return util.rjson(p.dir / "plan.json", {}) or {}


# ---- claude stages ------------------------------------------------------------------------
def refs(ctx):
    kit = util.SKILL / "roblox-story-kit/engine"
    common.copy_refs(ctx, {
        "story.md": util.SKILL / "references/story.md", "PLAYBOOK.md": kit / "PLAYBOOK.md",
        "town.md": util.SKILL / "references/town.md", "town.py": util.SKILL / "town-kit/town.py",
        "example_shots.py": util.SKILL / "town-kit/example/light_bulb/shots.py",
        "backgrounds.md": util.SKILL / "references/backgrounds.md", "scenes.py": util.SKILL / "town-kit/scenes.py",
        "setkit.py": util.SKILL / "town-kit/setkit.py"})
    api = api_index(kit)
    (ctx.p.dir / "_ref/api.txt").write_text(api, encoding="utf-8")


def api_index(kit):
    """Signatures of everything shots.py can call, taken from the kit's source so it cannot drift."""
    import ast
    out = []
    for f in sorted((kit / "rbx").glob("*.py")) + [kit / "tools/shotkit.py"]:
        src = f.read_text(encoding="utf-8")
        out.append(f"\n## {f.relative_to(kit).as_posix()}")
        for node in ast.parse(src).body:
            items = [node] if not isinstance(node, ast.ClassDef) else [node, *node.body]
            for n in items:
                if isinstance(n, ast.ClassDef):
                    out.append(f"class {n.name}")
                elif isinstance(n, ast.FunctionDef) and (not n.name.startswith("_") or n.name == "__init__"):
                    doc = (ast.get_docstring(n) or "").split("\n")[0]
                    pad = "  " if n is not node else ""
                    out.append(f"{pad}{n.name}({ast.unparse(n.args)})" + (f"  # {doc}" if doc else ""))
    return "\n".join(out)


def pitch_prompt(ctx, fb):
    refs(ctx)
    common.write_brief(ctx)
    policy.write_recent(ctx.p.dir)
    words = int(int(ctx.state["brief"].get("seconds", 150)) * WORDS_PER_SECOND)
    return common.prompt("town_pitch.md", fb, words=words)


def check_pitches(ctx):
    want = int(ctx.state.get("brief", {}).get("seconds", 150)) * WORDS_PER_SECOND
    bad = common.check_pitches(ctx)
    if bad:
        return bad
    for i, x in enumerate(common.load_pitches(ctx.p), 1):
        n = len(x["script"].split())
        if not .85 * want <= n <= 1.15 * want:
            return f"pitch {i}: the script has {n} words, it needs about {int(want)}"


def shots_prompt(ctx, fb):
    refs(ctx)
    return common.prompt("town_shots.md", fb, slug=ctx.p.slug)


def make_plan(ctx):
    sync_town()
    ctx.command(blender(util.HERE / "blender/shot_plan.py", ws(), ctx.p.slug), ws())


def check_shots(ctx):
    if not (ctx.p.dir / "shots.py").is_file():
        return "shots.py was not written"
    text = (ctx.p.dir / "shots.py").read_text(encoding="utf-8")
    unused = [n for n in util.rjson(ctx.p.dir / "places.json", {}) or {} if not re.search(rf"\b{n}\(", text)]
    if unused:
        return "shots.py never uses these places from places.py: " + ", ".join(unused)
    try:
        make_plan(ctx)
    except Failed as e:
        return str(e)


def min_places(ctx):
    s = int(ctx.state.get("brief", {}).get("seconds", 150))
    return 3 if s >= 120 else 2 if s >= 45 else 1


def shoot_places(ctx):
    """Build and photograph every place of places.py, then put them on contact sheets."""
    sync_town()
    out = ctx.p.dir / "places"
    shutil.rmtree(out, ignore_errors=True)
    (ctx.p.dir / "places.json").unlink(missing_ok=True)
    ctx.command(blender(util.HERE / "blender/place_stills.py", ws(), ctx.p.slug), ws(), quiet=True)
    names = util.rjson(ctx.p.dir / "places.json")
    util.wjson(out / "items.json", [[str(out / f"{n}.png"), n] for n in names])
    ctx.command(kit_py(util.HERE / "sheet.py", out / "items.json", out), ws(), quiet=True)
    return names


def sets(ctx):
    """Claude designs places for this story, then looks at their pictures and fixes the weak ones."""
    refs(ctx)
    policy.write_recent(ctx.p.dir)
    need = min_places(ctx)

    def check():
        if not (ctx.p.dir / "places.py").is_file():
            return "places.py was not written"
        try:
            names = shoot_places(ctx)
        except Failed as e:
            return str(e)
        if len(names) < need:
            return f"places.py has {len(names)} places, this film needs at least {need}"

    ctx.claude("sets", lambda fb: common.prompt("town_sets.md", fb, min=need), check)
    ctx.log("Đã chụp ảnh bối cảnh, soát lại một lượt")
    ctx.claude("sets", lambda fb: common.prompt("town_sets_review.md", fb), check)
    ctx.log("Bối cảnh: " + ", ".join(util.rjson(ctx.p.dir / "places.json")))


# ---- local stages -------------------------------------------------------------------------
def voice(ctx):
    sync_town()
    ctc = Path(ctx.cfg["ctc_dir"])
    if not (ctc / "model.onnx").is_file():
        raise Failed(f"Thiếu model khớp từ (CTC) ở {ctc}")
    ctx.command(kit_py("town/town_voice.py", ctx.p.slug, "--model", "models/kokoro-v1.0.onnx",
                       "--voices", "models/voices-v1.0.bin", "--ctc", ctc), ws(),
                lambda line: re.match(r"\d+:\S+@", line))          # drop the word-by-word listing
    seconds = util.rjson(ctx.p.dir / "audio/words.json")[-1]["end"] + .25
    if seconds > 179:
        ctx.p.stage_set("policy", status="pending")
        policy.back_to_script(ctx, f"Lời đọc dài {seconds:.0f} giây, Short tối đa 180 giây: hãy cắt bớt lời.")


def stills(ctx, only=None):
    """One picture per shot (its middle), then contact sheets for the review: all shots, or just `only`."""
    sync_town()
    shots = plan(ctx.p)["shots"]
    pv = ctx.p.dir / "preview"
    for old in pv.glob("s*.png"):
        old.unlink()
    times = {s["id"]: round((s["t0"] + s["t1"]) / 2, 2) for s in shots}
    done = [0]

    def line(text):
        if text.startswith("STILL "):
            done[0] += 1
            ctx.progress(done[0], len(shots), "ảnh")

    ctx.progress(0, len(shots), "ảnh")
    ctx.command(blender(ws() / "town/town_render.py", ctx.p.slug, "--still", ",".join(map(str, times.values()))), ws(), line, quiet=True)
    items = []
    for s in shots:
        src = pv / f"s{times[s['id']]:06.2f}.png"
        dst = pv / f"shot_{s['id']:03d}.png"
        if src.is_file():
            os.replace(src, dst)
        if not dst.is_file():
            raise Failed(f"Không render được ảnh cảnh {s['id']}")
        if only is None or s["id"] in only:
            items.append([str(dst), f"#{s['id']}  {times[s['id']]}s"])
    util.wjson(pv / "items.json", items)
    ctx.command(kit_py(util.HERE / "sheet.py", pv / "items.json", pv), ws(), quiet=True)


def review(ctx):
    """Claude looks at the sheets and fixes shots.py; re-shoot the stills while it keeps changing things."""
    notes = ctx.state.get("notes", "")
    for round_ in (1, 2):
        before = {s["id"]: s["hash"] for s in plan(ctx.p)["shots"]}
        (ctx.p.dir / "review.json").unlink(missing_ok=True)
        refs(ctx)
        extra = f"\n## Notes from the user (do these first)\n{notes}\n" if notes and round_ == 1 else ""
        if round_ == 2:
            extra = ("\n## Second pass\nThe sheets show only the shots that changed in the first pass. All the others were already "
                     "checked: do not report them as unchecked.\n")

        def check():
            if util.rjson(ctx.p.dir / "review.json") is None:
                return "review.json was not written"
            return check_shots(ctx)

        ctx.claude("revise" if notes and round_ == 1 else "review", lambda fb: common.prompt("town_review.md", fb, notes=extra), check)
        changed = {s["id"] for s in plan(ctx.p)["shots"] if before.get(s["id"]) != s["hash"]}
        if not changed:
            ctx.log(f"Vòng duyệt {round_}: không có cảnh nào đổi")
            break
        ctx.log(f"Vòng duyệt {round_}: đã sửa {len(changed)} cảnh, chụp lại ảnh")
        stills(ctx, changed)          # the next round reads only what changed: fewer tokens
    ctx.p.update(lambda s: s.update(notes=""))


def quality(ctx):
    q = ctx.state.get("quality", "draft")
    return q if q in QUALITY else "draft"


def render(ctx):
    make_plan(ctx)          # shots.py may have been edited by hand since the stills
    shots = plan(ctx.p)["shots"]
    frames = ctx.p.dir / "frames"
    q = quality(ctx)
    common.drop_changed(ctx, shots, frames, FRAME, q)
    common.render_parallel(
        ctx, shots, frames, FRAME,
        lambda ids: blender(ws() / "town/town_render.py", ctx.p.slug, "--shots", ",".join(map(str, sorted(ids))), *QUALITY[q]), ws())


def sound(ctx):
    sync_town()
    slug = ctx.p.slug
    ctx.progress(0, 3, "bước")
    ctx.command(kit_py("tools/blend.py", slug, "cues"), ws())
    ctx.progress(1, 3, "bước")
    quiet = plan(ctx.p).get("quiet")
    ctx.command(kit_py("town/town_sounds.py", slug, *(["--quiet", quiet] if quiet else [])), ws())
    ctx.progress(2, 3, "bước")
    ctx.command(kit_py("tools/mix.py", "--video", slug, "--music-db", "-13"), ws())
    ctx.progress(3, 3, "bước")


def finish(ctx):
    sync_town()
    final = ctx.p.dir / "out/final.mp4"
    common.keep_old(final)
    ctx.command(kit_py("town/town_finish.py", ctx.p.slug), ws())
    common.check_video(ctx, final, *SIZE, plan(ctx.p)["end"])


STAGES = [
    Stage("pitch", "Ý tưởng & kịch bản", "claude", prompt=pitch_prompt, check=check_pitches),
    Stage("gate_script", "Duyệt kịch bản", "gate"),
    policy.STAGE,
    Stage("voice", "Giọng đọc", "local", run=voice),
    Stage("sets", "Thiết kế bối cảnh", "claude", run=sets),
    Stage("shots", "Dựng cảnh", "claude", prompt=shots_prompt, check=check_shots),
    Stage("stills", "Ảnh thử", "local", run=lambda ctx: (make_plan(ctx), stills(ctx))),
    Stage("review", "Soát ảnh", "claude", run=review),
    Stage("gate_stills", "Duyệt hình", "gate"),
    Stage("render", "Render", "local", run=render),
    Stage("sound", "Âm thanh", "local", run=sound),
    Stage("finish", "Phụ đề & xuất", "local", run=finish),
    Stage("publish", "Nội dung đăng", "claude", prompt=common.publish_prompt, check=common.check_publish),
    Stage("gate_final", "Duyệt video", "gate"),
]

EXAMPLES = {"light_bulb": "Light Bulb Town, đoạn thử 13 giây", "light_bulb_full": "Light Bulb Town, bản đầy đủ 60 giây"}


def create(p, opts):
    """Folder setup. An example comes with script and shots, so no Claude stage runs."""
    name = opts.get("example")
    if name not in EXAMPLES:
        return []
    src = util.SKILL / "town-kit/example" / name
    for f in ("script.txt", "shots.py"):
        shutil.copyfile(src / f, p.dir / f)
    return ["pitch", "gate_script", "policy", "sets", "shots", "review", "publish"]


def write_script(p, title, script):
    (p.dir / "script.txt").write_text(f"# {title}\n{script.strip()}\n", encoding="utf-8")


def script_of(p):
    f = p.dir / "script.txt"
    return f.read_text(encoding="utf-8") if f.is_file() else ""


def scenes(p, live):
    return common.scene_view(plan(p).get("shots", []), p.dir / "frames", FRAME, live)


def frame_path(p, n):
    return f"frames/{FRAME.format(n)}"


def stills_of(p):
    pv = p.dir / "preview"
    return [{"id": s["id"], "desc": s["desc"], "file": f"preview/shot_{s['id']:03d}.png"}
            for s in plan(p).get("shots", []) if (pv / f"shot_{s['id']:03d}.png").is_file()]


CREDITS = "Built with roblox-story-kit (MIT) and Montserrat (OFL). Characters, sets and sounds are original."
