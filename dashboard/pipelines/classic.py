"""The first pipeline: RobloxRig.blend cast, motion.py, 3:4, keyframes at 60 fps and video at 30 fps."""
import shutil
from pathlib import Path

import util
from engine import Failed, Stage
from pipelines import common, policy

ID, DIR, LABEL = "classic", "classic", "Cổ điển 3:4"
SIZE = (1080, 1440)
FRAME = "{:06d}.jpg"
SCRIPTS = util.SKILL / "scripts"


def system_py(*args):
    return [*util.config()["system_python"].split(), *map(str, args)]


def audio_dir(p):
    return p.load().get("audio", "Audio01")


def frames_dir(p):
    d = p.load().get("frames_dir")          # an imported film keeps its frames where they are (read only)
    return Path(d) if d else p.dir / "frames"


def timeline(p):
    return util.rjson(p.dir / "timeline.json", {}) or {}


def sections(p):
    """Sections as scenes: frame numbers are those of the 30 fps output."""
    tl = timeline(p)
    fps = tl.get("fps", 60)
    out = []
    for name, first, last in tl.get("sections", []):
        words = next((ln[3] for ln in tl.get("lines", []) if first <= ln[0] <= last), name)
        out.append({"id": name, "a": first // 2 + 1, "b": (last - 1) // 2 + 1, "desc": f"{name}: {words}"[:90],
                    "t0": round((first - 1) / fps, 2), "t1": round(last / fps, 2)})
    return out


def refs(ctx):
    ex = Path(ctx.cfg["classic_example"])
    common.copy_refs(ctx, {
        "story.md": util.SKILL / "references/story.md", "blender.md": util.SKILL / "references/blender.md",
        "motion.py": SCRIPTS / "motion.py", "contract.md": common.PROMPTS / "classic_contract.md",
        "example_film.py": ex / "film.py", "example_mix.py": ex / "mix.py"})


def pitch_prompt(ctx, fb):
    policy.write_recent(ctx.p.dir)
    refs(ctx)
    common.write_brief(ctx)
    return common.prompt("classic_pitch.md", fb, words=int(int(ctx.state["brief"].get("seconds", 60)) * 2.6))


def check_timeline(ctx):
    """Run mix.py and make sure the sections it wrote are usable."""
    for f in ("mix.py", "film.py"):
        if not (ctx.p.dir / f).is_file():
            raise Failed(f"{f} was not written")
    ctx.command(system_py("mix.py"), ctx.p.dir)
    tl = timeline(ctx.p)
    secs = tl.get("sections")
    if not secs or secs[0][1] != 1 or secs[-1][2] != tl.get("frames"):
        raise Failed("timeline.json: sections must start at frame 1 and end at \"frames\"")
    for x, y in zip(secs, secs[1:]):
        if y[1] != x[2] + 1:
            raise Failed(f"timeline.json: gap or overlap between {x[0]} and {y[0]}")
    for f in (ctx.p.dir / audio_dir(ctx.p) / "Film_Mix.wav", ctx.p.dir / "captions.ass"):
        if not f.is_file():
            raise Failed(f"mix.py did not write {f.name}")


def render_cmd(ctx, mode, out, names):
    cast = Path(ctx.cfg["cast"])
    if not cast.is_file():
        raise Failed(f"Thiếu dàn nhân vật {cast} (dựng bằng scripts/cast.py)")
    if not util.blender():
        raise Failed("Không tìm thấy Blender")
    return system_py(SCRIPTS / "classic_render.py", ctx.p.dir, cast, mode, out, "--blender", util.blender(),
                     "--sections", ",".join(names))


def stills(ctx):
    pv = ctx.p.dir / "preview"
    pv.mkdir(exist_ok=True)
    for old in pv.glob("*.jpg"):
        old.unlink()
    names = [s["id"] for s in sections(ctx.p)]
    done = [0]

    def line(text):
        if text.startswith("SECTION ") and text.endswith(": done"):
            done[0] += 1
            ctx.progress(done[0], len(names), "phân đoạn")

    ctx.progress(0, len(names), "phân đoạn")
    ctx.command(render_cmd(ctx, "stills", pv, names), ctx.p.dir, line)
    items = [[str(f), f.stem.rsplit("_", 1)[0] + "  " + f.stem.rsplit("_", 1)[-1]]
             for f in sorted(pv.glob("*.jpg")) if not f.name.startswith(("sheet_", "tmp_"))]
    if not items:
        raise Failed("film.py không tạo ảnh thử nào")
    util.wjson(pv / "items.json", items)
    ctx.command([ctx.cfg["kit_python"], util.HERE / "sheet.py", pv / "items.json", pv], ctx.p.dir, quiet=True)


def check_scenes(ctx):
    try:
        check_timeline(ctx)
        stills(ctx)
    except Failed as e:
        return str(e)


def scenes_prompt(ctx, fb):
    refs(ctx)
    return common.prompt("classic_scenes.md", fb, audio=audio_dir(ctx.p))


def voice(ctx):
    n = 1
    while (ctx.p.dir / f"Audio{n:02d}").exists():      # voice.py wants a new folder
        n += 1
    name = f"Audio{n:02d}"
    paths, roles = Path(ctx.cfg["voice_paths"]), Path(ctx.cfg["roles"])
    if not paths.is_file():
        raise Failed(f"Thiếu cấu hình Chatterbox: {paths}")
    ctx.command(system_py(SCRIPTS / "voice.py", ctx.p.dir / "story.txt", ctx.p.dir / name, "--chatterbox", paths,
                          *(["--roles", roles] if roles.is_file() else [])), ctx.p.dir)
    ctx.p.update(lambda s: s.update(audio=name))


def review(ctx):
    notes = ctx.state.get("notes", "")
    for round_ in (1, 2):
        before = (ctx.p.dir / "film.py").read_bytes()
        (ctx.p.dir / "review.json").unlink(missing_ok=True)
        refs(ctx)
        extra = f"\n## Notes from the user (do these first)\n{notes}\n" if notes and round_ == 1 else ""

        def check():
            if util.rjson(ctx.p.dir / "review.json") is None:
                return "review.json was not written"
            return check_scenes(ctx)

        ctx.claude("revise" if extra else "review", lambda fb: common.prompt("classic_review.md", fb, notes=extra), check)
        if (ctx.p.dir / "film.py").read_bytes() == before:
            ctx.log(f"Vòng duyệt {round_}: không sửa gì thêm")
            break
    ctx.p.update(lambda s: s.update(notes=""))


def render(ctx):
    check_timeline(ctx)
    secs = sections(ctx.p)
    frames = frames_dir(ctx.p)
    code = str(hash_of(ctx.p.dir / "film.py"))
    for s in secs:
        s["hash"] = f"{code}|{s['a']}|{s['b']}"       # film.py is one file: any edit re-renders every section
    common.drop_changed(ctx, secs, frames, FRAME, "final")
    common.render_parallel(ctx, secs, frames, FRAME,
                           lambda names: render_cmd(ctx, "final", frames, sorted(names)), ctx.p.dir)


def hash_of(f):
    import hashlib
    return hashlib.sha1(f.read_bytes()).hexdigest()[:12]


def sound(ctx):
    ctx.command(system_py("mix.py"), ctx.p.dir)


def finish(ctx):
    final = ctx.p.dir / "out/final.mp4"
    common.keep_old(final)
    mix = ctx.p.dir / audio_dir(ctx.p) / "Film_Mix.wav"
    ctx.command(system_py(SCRIPTS / "classic_finish.py", frames_dir(ctx.p), mix, ctx.p.dir / "captions.ass", final), ctx.p.dir)
    tl = timeline(ctx.p)
    common.check_video(ctx, final, *SIZE, tl["frames"] / tl.get("fps", 60))


STAGES = [
    Stage("pitch", "Ý tưởng & kịch bản", "claude", prompt=pitch_prompt, check=common.check_pitches),
    Stage("gate_script", "Duyệt kịch bản", "gate"),
    policy.STAGE,
    Stage("voice", "Giọng đọc", "local", run=voice),
    Stage("scenes", "Dựng cảnh", "claude", prompt=scenes_prompt, check=check_scenes),
    Stage("review", "Soát ảnh", "claude", run=review),
    Stage("gate_stills", "Duyệt hình", "gate"),
    Stage("render", "Render", "local", run=render),
    Stage("sound", "Âm thanh", "local", run=sound),
    Stage("finish", "Phụ đề & xuất", "local", run=finish),
    Stage("publish", "Nội dung đăng", "claude", prompt=common.publish_prompt, check=common.check_publish),
    Stage("gate_final", "Duyệt video", "gate"),
]

EXAMPLES = {"film01": "The Red String: nạp 3896 khung đã render (chỉ đọc), chỉ xuất lại MP4"}


def create(p, opts):
    if opts.get("example") != "film01":
        return []
    src = Path(util.config()["classic_example"])
    frames = Path(util.config().get("film01_frames", "D:/Film01_render/final"))
    for f in ("story.txt", "film.py", "mix.py", "timeline.json", "captions.ass"):
        shutil.copyfile(src / f, p.dir / f)
    (p.dir / "Audio01").mkdir(exist_ok=True)
    shutil.copyfile(src / "Audio01/Film_Mix.wav", p.dir / "Audio01/Film_Mix.wav")
    p.update(lambda s: s.update(audio="Audio01", frames_dir=str(frames), imported=True))
    return ["pitch", "gate_script", "policy", "voice", "scenes", "review", "gate_stills", "render", "sound", "publish"]


def write_script(p, title, script):
    rows = [r.strip() for r in script.splitlines() if r.strip()]
    rows = [r if r[:2] in ("N ", "M ", "D ", "F ") else f"N {r}" for r in rows]
    (p.dir / "story.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")


def script_of(p):
    f = p.dir / "story.txt"
    return f.read_text(encoding="utf-8") if f.is_file() else ""


def scenes(p, live):
    return common.scene_view(sections(p), frames_dir(p), FRAME, live)


def stills_of(p):
    pv = p.dir / "preview"
    return [{"id": f.stem, "desc": f.stem, "file": f"preview/{f.name}"}
            for f in sorted(pv.glob("*.jpg")) if not f.name.startswith(("sheet_", "tmp_"))]


CREDITS = "Base model: RobloxRig.blend, supplied by the user. Made with the roblox-shorts skill (MIT)."
