"""Stages shared by both pipelines: parallel render with live per-scene progress, publish text, checks."""
import json
import os
import shutil
import subprocess
import threading
import time
from collections import deque
from pathlib import Path

import util
from engine import Failed

PROMPTS = util.HERE / "prompts"


def prompt(name, feedback="", **values):
    text = (PROMPTS / name).read_text(encoding="utf-8")
    for k, v in values.items():
        text = text.replace("{" + k + "}", str(v))
    if feedback:
        text += f"\n\n## The last attempt failed this check, fix exactly this\n```\n{feedback}\n```\n"
    return text


def write_brief(ctx):
    b = ctx.state.get("brief", {})
    (ctx.p.dir / "brief.md").write_text(
        f"# Brief from the user\n\nIdea (may be in Vietnamese): {b.get('idea') or '(open: invent one)'}\n"
        f"Target length: about {b.get('seconds', 60)} seconds\n", encoding="utf-8")


def copy_refs(ctx, files):
    """files: {name in _ref: source path}. Claude only reads inside the project folder."""
    ref = ctx.p.dir / "_ref"
    ref.mkdir(exist_ok=True)
    for name, src in files.items():
        if Path(src).is_file():
            shutil.copyfile(src, ref / name)


def load_pitches(p):
    d = util.rjson(p.dir / "pitches.json", {}) or {}
    items = d.get("pitches") if isinstance(d, dict) else d
    return [x for x in (items or []) if isinstance(x, dict) and x.get("title") and isinstance(x.get("script"), str)][:2]


def check_pitches(ctx):
    items = load_pitches(ctx.p)
    if not items:
        return "pitches.json is missing or not {\"pitches\": [{\"title\":…, \"script\":…}]}"
    want = int(ctx.state.get("brief", {}).get("seconds", 60)) * 2.2
    for i, x in enumerate(items, 1):
        n = len(x["script"].split())
        if n < want:
            return f"pitch {i}: the script has only {n} words, it needs at least {int(want)}"


def publish_prompt(ctx, feedback):
    return prompt("publish.md", feedback)


def check_publish(ctx):
    d = util.rjson(ctx.p.dir / "publish.json")
    if not isinstance(d, dict) or not d.get("title") or not d.get("description"):
        return "publish.json needs \"title\" and \"description\""
    if not d.get("ai_disclosure") or not isinstance(d.get("made_for_kids"), bool):
        return "publish.json needs \"ai_disclosure\" (text) and \"made_for_kids\" (true/false)"


def probe(video):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height,codec_type",
                                   "-of", "json", str(video)], capture_output=True, text=True, timeout=120).stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    return {"w": v["width"], "h": v["height"], "duration": round(float(j["format"]["duration"]), 2),
            "audio": any(s["codec_type"] == "audio" for s in j["streams"]), "mb": round(Path(video).stat().st_size / 2**20, 1)}


def check_video(ctx, video, width, height, seconds):
    if not video.is_file():
        raise Failed(f"Không thấy {video}")
    info = probe(video)
    bad = []
    if (info["w"], info["h"]) != (width, height):
        bad.append(f"kích thước {info['w']}×{info['h']}, cần {width}×{height}")
    if not info["audio"]:
        bad.append("không có âm thanh")
    if info["duration"] > 180:
        bad.append(f"dài {info['duration']} s, quá 180 s nên không còn là Short")
    if abs(info["duration"] - seconds) > 1.5:
        bad.append(f"dài {info['duration']} s, lời đọc {seconds:.1f} s")
    ctx.p.update(lambda s: s.update(video={**info, "file": video.relative_to(ctx.p.dir).as_posix(), "t": time.time()}))
    if bad:
        raise Failed("; ".join(bad))
    ctx.log(f"Video đạt: {info['w']}×{info['h']}, {info['duration']} s, {info['mb']} MB")


def keep_old(path):
    """A finished (maybe approved) video is never overwritten: rename it to the next version first."""
    if path.is_file():
        n = 1
        while path.with_name(f"{path.stem}.v{n}{path.suffix}").exists():
            n += 1
        path.rename(path.with_name(f"{path.stem}.v{n}{path.suffix}"))


# ---- render -------------------------------------------------------------------------------
def split(scenes, frames_left, n):
    """Give each worker its own scenes (never shared), balanced by the frames still to do."""
    groups = [[] for _ in range(n)]
    load = [0] * n
    for s in sorted(scenes, key=lambda s: -frames_left[s]):
        k = load.index(min(load))
        groups[k].append(s)
        load[k] += frames_left[s]
    return [g for g in groups if g]


def drop_changed(ctx, scenes, frames_dir, name, quality):
    """Delete rendered frames of scenes whose code or timing changed, or all of them on a quality change."""
    state = ctx.state
    old = state.get("rendered", {})
    everything = state.get("rendered_quality") not in (None, quality)
    for s in scenes:
        sid = str(s["id"])
        if everything or (sid in old and old[sid] != s["hash"]):
            old_frames = [f for f in (frames_dir / name.format(n) for n in range(s["a"], s["b"] + 1)) if f.is_file()]
            for f in old_frames:
                f.unlink()
            if old_frames:          # nothing rendered yet: nothing to report
                ctx.log(f"Cảnh {sid} đã đổi, render lại")
    ctx.p.update(lambda st: st.update(rendered={str(s["id"]): s["hash"] for s in scenes}, rendered_quality=quality))


def render_parallel(ctx, scenes, frames_dir, name, make_cmd, cwd):
    """One automatic retry: Blender's GPU driver can crash now and then. Finished frames are kept."""
    try:
        _render(ctx, scenes, frames_dir, name, make_cmd, cwd)
    except Failed as e:
        if not str(e).startswith("Worker "):          # not a crash: low memory, full disk
            raise
        ctx.log(f"Render bị ngắt, thử lại một lần: {str(e).splitlines()[-1][:160]}", "warn")
        for proc in ctx.engine.procs.get(ctx.p.slug, []):
            util.kill(proc)
        _render(ctx, scenes, frames_dir, name, make_cmd, cwd)


def _render(ctx, scenes, frames_dir, name, make_cmd, cwd):
    """scenes = [{id, a, b}]; make_cmd(ids) starts one worker for those scenes."""
    frames_dir.mkdir(parents=True, exist_ok=True)
    total = sum(s["b"] - s["a"] + 1 for s in scenes)

    def have():
        return set(os.listdir(frames_dir))

    def left(files):
        return {s["id"]: sum(name.format(f) not in files for f in range(s["a"], s["b"] + 1)) for s in scenes}

    todo = left(have())
    pending = [sid for sid, n in todo.items() if n]
    done0 = total - sum(todo.values())
    ctx.progress(done0, total, "khung")
    if not pending:
        ctx.log("Mọi khung đã có sẵn, không render lại")
        return
    wanted = max(1, min(6, int(ctx.state.get("workers", 2))))
    free = util.ram()[0]
    need = ctx.cfg["min_free_ram_gb"]
    workers = min(wanted, max(0, int(free // need)))
    if not workers:
        raise Failed(f"Chỉ còn {free:.1f} GB RAM trống, mỗi worker cần khoảng {need} GB. Đóng bớt ứng dụng rồi bấm chạy tiếp.")
    if workers < wanted:
        ctx.log(f"RAM trống {free:.1f} GB: dùng {workers} worker thay vì {wanted}", "warn")
    if util.disk_free(frames_dir) < ctx.cfg["min_free_disk_gb"]:
        raise Failed("Ổ đĩa sắp đầy, không render")

    order = [x["id"] for x in scenes]                 # a worker renders its scenes in film order
    groups = [sorted(g, key=order.index) for g in split(pending, todo, workers)]
    live = ctx.engine.live.setdefault(ctx.p.slug, {})
    live["workers"] = [{"id": i + 1, "scenes": g, "scene": g[0], "alive": True} for i, g in enumerate(groups)]
    errors = []

    def pump(w, proc, tail):
        for line in proc.stdout:
            tail.append(line.rstrip())
            if line.startswith(("SHOT ", "SECTION ", "RENDER DONE", "TIMELINE", "PAUSED")):
                ctx.log(f"W{w['id']}: {line.strip()[:200]}")
        proc.wait()
        w["alive"] = False
        util.release(proc)
        if proc.returncode and ctx.p.slug not in ctx.engine.stopping:
            errors.append(f"Worker {w['id']} lỗi:\n" + "\n".join(tail))

    threads = []
    for w, g in zip(live["workers"], groups):
        proc = ctx.spawn(make_cmd(g), cwd)
        t = threading.Thread(target=pump, args=(w, proc, deque(maxlen=15)), daemon=True)
        t.start()
        threads.append(t)
    samples = deque(maxlen=40)
    while any(t.is_alive() for t in threads):
        time.sleep(1)
        files = have()
        todo = left(files)
        done = total - sum(todo.values())
        ctx.progress(done, total, "khung")
        for w in live["workers"]:
            w["scene"] = next((s for s in w["scenes"] if todo[s]), None) if w["alive"] else None
        now = time.time()
        samples.append((now, done))
        t0, d0 = samples[0]
        if done > d0:
            rate = (done - d0) / (now - t0)
            live.update(rate=round(rate, 2), eta=int((total - done) / rate))
        if util.disk_free(frames_dir) < 1:
            errors.append("Ổ đĩa đầy, đã dừng render")
            break
        if errors:
            break
    ctx.alive()
    if errors:
        raise Failed(errors[0])
    missing = sum(left(have()).values())
    if missing:
        raise Failed(f"Còn thiếu {missing} khung sau khi render")
    ctx.progress(total, total, "khung")


def scene_view(scenes, frames_dir, name, live):
    """What the dashboard shows for each scene."""
    try:
        files = set(os.listdir(frames_dir))
    except OSError:
        files = set()
    by = {w["scene"]: w["id"] for w in live.get("workers", []) if w.get("alive") and w.get("scene") is not None}
    out = []
    for s in scenes:
        have = [f for f in range(s["a"], s["b"] + 1) if name.format(f) in files]
        total = s["b"] - s["a"] + 1
        state = "done" if len(have) == total else "rendering" if s["id"] in by else "partial" if have else "waiting"
        out.append({"id": s["id"], "desc": s["desc"], "t0": s["t0"], "t1": s["t1"], "done": len(have), "total": total,
                    "state": state, "worker": by.get(s["id"]), "last": have[-1] if have else None})
    return out
