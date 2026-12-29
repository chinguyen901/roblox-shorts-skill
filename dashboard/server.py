#!/usr/bin/env python3
"""Local film factory dashboard for roblox-shorts. Listens on 127.0.0.1 only.

python dashboard/server.py [--port 8766] [--no-browser]
"""
import argparse
import json
import mimetypes
import re
import shutil
import sys
import threading
import time
import unicodedata
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import util  # noqa: E402
from engine import Engine, passed_by  # noqa: E402
from pipelines import classic, common, policy, town  # noqa: E402

WEB = util.HERE / "web"
PIPELINES = {town.ID: town, classic.ID: classic}
ENGINE = None
_tools = {"t": 0, "v": {}}


# ---- what the browser sees ----------------------------------------------------------------
def tools():
    if time.time() - _tools["t"] > 30:
        c = util.config()
        _tools.update(t=time.time(), v={
            "blender": bool(util.blender()), "ffmpeg": bool(shutil.which("ffmpeg") and shutil.which("ffprobe")),
            "claude": bool(shutil.which(c["claude"])), "kit": Path(c["kit_python"]).is_file(),
            "ctc": (Path(c["ctc_dir"]) / "model.onnx").is_file(), "cast": Path(c["cast"]).is_file(),
            "chatterbox": Path(c["voice_paths"]).is_file()})
    return _tools["v"]


def system():
    free, total = util.ram()
    return {"ram_free": round(free, 1), "ram_total": round(total, 1), "cpu": util.cpu(),
            "disk_free": round(util.disk_free(util.config()["workspace"]), 1), "workspace": util.config()["workspace"],
            "tools": tools()}


def usage_by_model(state):
    out = {}
    for u in state.get("usage", []):
        family = next((t for t in ("opus", "sonnet", "haiku") if t in u["model"]), u["model"])
        m = out.setdefault(family, {"in": 0, "out": 0, "cache_read": 0, "cache_write": 0, "cost": 0, "calls": 0})
        for k in ("in", "out", "cache_read", "cache_write", "cost"):
            m[k] += u.get(k, 0)
        m["calls"] += 1
    return out


def summary(p):
    s = p.load()
    pipe = PIPELINES[s["pipeline"]]
    st = s.get("stages", {})
    routing = util.models()["stages"]
    stages = []
    old = passed_by(pipe.STAGES, st)
    for x in pipe.STAGES:
        v = {"status": "skipped"} if x.id in old else st.get(x.id, {})
        stages.append({"id": x.id, "label": x.label, "kind": x.kind, "status": v.get("status", "pending"),
                       "seconds": v.get("seconds", 0), "started": v.get("started"), "error": v.get("error"),
                       "model": (v.get("model") or routing[x.model_key]["model"]) if x.kind == "claude" else None})
    current = next((x for x in stages if x["status"] not in ("done", "skipped")), None)
    if ENGINE.busy(p.slug):
        status = "running" if ENGINE.active == p.slug else "queued"
    elif not current:
        status = "done"
    else:
        status = {"waiting": "waiting", "failed": "failed"}.get(current["status"], "idle")
    live = ENGINE.live.get(p.slug, {})
    thumbs = sorted((p.dir / "preview").glob("shot_*.png")) or \
        sorted(f for f in (p.dir / "preview").glob("*.jpg") if not f.name.startswith(("sheet_", "tmp_")))
    return {"slug": p.slug, "title": s.get("title") or p.slug, "pipeline": s["pipeline"], "pipeline_label": pipe.LABEL,
            "status": status, "current": current["id"] if current else None, "stages": stages, "created": s.get("created", 0),
            "progress": live.get("progress"), "eta": live.get("eta"), "usage": usage_by_model(s),
            "machine_seconds": round(sum(v.get("seconds", 0) for x, v in st.items()
                                         if next((y.kind for y in pipe.STAGES if y.id == x), "") == "local")),
            "thumb": f"preview/{thumbs[0].name}" if thumbs else "@frame/150" if s.get("imported") else None}


def detail(p):
    s = p.load()
    pipe = PIPELINES[s["pipeline"]]
    live = ENGINE.live.get(p.slug, {})
    scenes = pipe.scenes(p, live)
    latest = None
    rendering = [x for x in scenes if x["state"] == "rendering" and x["last"]]
    for x in rendering or [x for x in scenes if x["last"]][-1:]:
        frames = pipe.frames_dir(p) if pipe is classic else p.dir / "frames"
        f = frames / pipe.FRAME.format(x["last"])
        if f.is_file():
            latest = {"scene": x["id"], "frame": x["last"], "f": f"@frame/{x['last']}"}
    video = s.get("video")
    if video and not (p.dir / video["file"]).is_file():
        video = None
    if not ENGINE.logs.get(p.slug) and (p.dir / "dash.log").is_file():       # after a restart
        for line in (p.dir / "dash.log").read_text(encoding="utf-8", errors="replace").splitlines()[-60:]:
            m = re.match(r"(\d\d:\d\d:\d\d) \[(\w+)\] (.*)", line)
            if m:
                ENGINE.events(p).append({"t": m[1], "stage": m[2], "level": "info", "text": m[3]})
    return {**summary(p), "brief": s.get("brief", {}), "quality": s.get("quality", "draft"), "workers": s.get("workers", 2),
            "scenes": scenes, "live": {k: v for k, v in live.items() if k in ("workers", "rate", "eta", "progress")},
            "latest": latest, "log": list(ENGINE.events(p))[-80:], "pitches": common.load_pitches(p),
            "script": pipe.script_of(p), "stills": pipe.stills_of(p), "review": util.rjson(p.dir / "review.json"),
            "publish": util.rjson(p.dir / "publish.json"), "video": video, "credits": pipe.CREDITS,
            "escalations": s.get("escalations", []), "blocked": s.get("blocked"), "policy": policy.verdict(p.dir), "approved": s.get("approved"), "imported": s.get("imported", False),
            "folder": str(p.dir)}


def snapshot(slug):
    projects = []
    for p in ENGINE.projects():
        try:
            projects.append(summary(p))
        except Exception as e:           # one broken folder must not blank the dashboard
            print(f"{p.slug}: {e}", file=sys.stderr)
    projects.sort(key=lambda x: -x["created"])
    current = None
    if slug:
        try:
            current = detail(ENGINE.project(slug))
        except ValueError:
            pass
    return {"system": system(), "models": util.models()["stages"], "projects": projects, "project": current,
            "examples": {k: v.EXAMPLES for k, v in PIPELINES.items()}}


# ---- actions ------------------------------------------------------------------------------
def slugify(text, pipe):
    text = text.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:36].strip("-") or "phim"
    base, k = s, 2
    while any((ENGINE.root(n) / s).exists() for n in PIPELINES):
        s, k = f"{base}-{k}", k + 1
    return s


def settings(b):
    out = {}
    if b.get("quality") in ("draft", "final"):
        out["quality"] = b["quality"]
    if b.get("workers"):
        out["workers"] = max(1, min(6, int(b["workers"])))
    return out


def create(b):
    pipe = PIPELINES[b.get("pipeline", "town")]
    example = b.get("example") or ""
    if example and example not in pipe.EXAMPLES:
        raise ValueError("không có ví dụ này")
    idea = str(b.get("idea") or "").strip()[:2000]
    title = pipe.EXAMPLES[example].split(",")[0].split(":")[0] if example else (idea.splitlines()[0][:70] if idea else "Phim mới")
    slug = slugify(example.replace("_", "-") if example else title, pipe)
    d = ENGINE.root(pipe.ID) / slug
    d.mkdir(parents=True)
    from engine import Project
    p = Project(d)
    p.update(lambda s: s.update(pipeline=pipe.ID, title=title, created=time.time(), stages={},
                                brief={"idea": idea, "seconds": max(10, min(175, int(b.get("seconds") or 150)))},
                                example=example,
                                **{"quality": "draft", "workers": 2, **settings(b)}))
    for sid in pipe.create(p, {"example": example}):
        p.stage_set(sid, status="skipped")
    ENGINE.log(p, "setup", f"Tạo dự án {pipe.LABEL}" + (f" từ ví dụ {example}" if example else ""))
    ENGINE.start(slug)
    return {"slug": slug}


def action(slug, name, b):
    p = ENGINE.project(slug)
    pipe = ENGINE.pipeline(p)
    ids = [x.id for x in pipe.STAGES]
    st = p.load().get("stages", {})

    def waiting(gate):
        if ENGINE.busy(slug) or st.get(gate, {}).get("status") != "waiting":
            raise ValueError("công đoạn này không chờ duyệt")

    if name == "stop":
        ENGINE.stop(slug)
        return {}
    if ENGINE.busy(slug):
        raise ValueError("phim đang chạy, hãy dừng trước")
    if name == "run":
        ENGINE.start(slug)
    elif name == "settings":
        p.update(lambda s: s.update(settings(b)))
    elif name == "approve":
        gate = b.get("gate")
        waiting(gate)
        if gate == "gate_script":
            script = str(b.get("script") or "").strip()
            title = str(b.get("title") or "").strip()[:120]
            if len(script.split()) < 8:
                raise ValueError("kịch bản quá ngắn")
            pipe.write_script(p, title, script)
            p.update(lambda s: s.update(title=title or s.get("title"), blocked=None))
        if gate == "gate_final":
            p.update(lambda s: s.update(approved={"t": time.time(), "video": s.get("video")}))
            if not p.load().get("example") and not p.load().get("imported"):
                policy.record(p, pipe.script_of(p))
        p.stage_set(gate, status="done")
        ENGINE.log(p, gate, "Đã duyệt")
        if gate != "gate_final":
            ENGINE.start(slug)
    elif name == "revise":
        gate = b.get("gate")
        waiting(gate)
        note = str(b.get("note") or "").strip()[:4000]
        if not note:
            raise ValueError("hãy ghi điều cần sửa")
        if gate == "gate_script":
            p.update(lambda s: s["brief"].update(idea=s["brief"].get("idea", "") + f"\n\nRevision note: {note}"))
            (p.dir / "policy.json").unlink(missing_ok=True)
            p.update(lambda s: s.update(blocked=None))
            ENGINE.reset(p, ids[:ids.index("policy") + 1])
        else:
            p.update(lambda s: s.update(notes=note, approved=None))
            ENGINE.reset(p, ids[ids.index("review"):])
        ENGINE.log(p, gate, f"Yêu cầu sửa: {note[:200]}")
        ENGINE.start(slug)
    elif name == "redo":
        scenes = {str(x["id"]): x for x in pipe.scenes(p, {})}
        chosen = [scenes[str(i)] for i in b.get("scenes", []) if str(i) in scenes]
        if not chosen:
            raise ValueError("chọn cảnh cần render lại")
        if p.load().get("imported"):
            raise ValueError("phim nạp vào dùng khung gốc (chỉ đọc), không render lại")
        frames = classic.frames_dir(p) if pipe is classic else p.dir / "frames"
        ranges = {str(x["id"]): x for x in (classic.sections(p) if pipe is classic else town.plan(p).get("shots", []))}
        for x in chosen:
            r = ranges[str(x["id"])]
            for n in range(r["a"], r["b"] + 1):
                (frames / pipe.FRAME.format(n)).unlink(missing_ok=True)
        ENGINE.reset(p, ["render", "sound", "finish", "gate_final"])
        ENGINE.log(p, "render", "Render lại cảnh " + ", ".join(str(x["id"]) for x in chosen))
        ENGINE.start(slug)
    elif name == "rerender":
        if p.load().get("imported"):
            raise ValueError("phim nạp vào dùng khung gốc (chỉ đọc)")
        p.update(lambda s: s.update(approved=None))
        ENGINE.reset(p, ids[ids.index("render"):])
        ENGINE.start(slug)
    else:
        raise ValueError("lệnh lạ")
    return {}


# ---- http ---------------------------------------------------------------------------------
class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def guard(self):
        """Only this machine's own page: blocks other websites and DNS rebinding."""
        port = self.server.server_address[1]
        hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        origin = self.headers.get("Origin")
        ok = self.headers.get("Host") in hosts and (not origin or urlparse(origin).netloc in hosts)
        if not ok:
            self.send_error(403)
        return ok

    def reply(self, code, data):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self.guard():
            return
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            if u.path == "/api/state":
                return self.reply(200, snapshot(q.get("p")))
            if u.path == "/api/events":
                return self.events(q.get("p"))
            if u.path == "/api/file":
                return self.file(self.media(q.get("p"), q.get("f", "")))
            name = "index.html" if u.path == "/" else unquote(u.path.lstrip("/"))
            f = (WEB / name).resolve()
            if f.parent != WEB.resolve():
                return self.send_error(404)
            return self.file(f)
        except ValueError as e:
            self.reply(400, {"error": str(e)})
        except (BrokenPipeError, ConnectionError):
            pass

    def do_POST(self):
        if not self.guard():
            return
        if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            return self.send_error(415)
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 200_000:
                return self.send_error(413)
            b = json.loads(self.rfile.read(n) or b"{}")
            parts = urlparse(self.path).path.strip("/").split("/")
            if parts == ["api", "projects"]:
                return self.reply(200, create(b))
            if len(parts) == 4 and parts[:2] == ["api", "projects"]:
                return self.reply(200, action(parts[2], parts[3], b))
            self.send_error(404)
        except (ValueError, KeyError) as e:
            self.reply(400, {"error": str(e)})

    def media(self, slug, rel):
        p = ENGINE.project(slug)
        pipe = ENGINE.pipeline(p)
        if rel.startswith("@frame/"):
            base = classic.frames_dir(p) if pipe is classic else p.dir / "frames"
            return base / pipe.FRAME.format(int(rel.split("/")[1]))
        f = (p.dir / rel).resolve()
        if not f.is_relative_to(p.dir.resolve()) or f.suffix.lower() not in (".png", ".jpg", ".mp4"):
            raise ValueError("file không được phép")
        return f

    def events(self, slug):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        last, beat = None, 0
        while True:
            data = json.dumps(snapshot(slug), ensure_ascii=False)
            if data != last or time.time() - beat > 10:
                self.wfile.write(f"data: {data}\n\n".encode())
                self.wfile.flush()
                last, beat = data, time.time()
            time.sleep(1)

    def file(self, f):
        if not f.is_file():
            return self.send_error(404)
        size = f.stat().st_size
        a, b = 0, size - 1
        m = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        if m and (m[1] or m[2]):
            a = int(m[1]) if m[1] else max(0, size - int(m[2]))
            b = min(int(m[2]), size - 1) if m[1] and m[2] else size - 1
            if a > b:
                return self.send_error(416)
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {a}-{b}/{size}")
        else:
            self.send_response(200)
        kind = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
        if f.suffix == ".js":
            kind = "text/javascript"
        self.send_header("Content-Type", kind + ("; charset=utf-8" if kind.startswith("text/") else ""))
        self.send_header("Content-Length", str(b - a + 1))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        with f.open("rb") as fh:
            fh.seek(a)
            left = b - a + 1
            while left > 0:
                chunk = fh.read(min(left, 1 << 20))
                if not chunk:
                    break
                self.wfile.write(chunk)
                left -= len(chunk)


def main():
    global ENGINE
    for stream in (sys.stdout, sys.stderr):             # a Windows console is cp1252 and cannot print Vietnamese
        stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--port", type=int, default=8766)
    ap.add_argument("--no-browser", action="store_true")
    o = ap.parse_args()
    util.refresh_path()
    util.cpu()
    try:
        ThreadingHTTPServer.allow_reuse_address = False     # a second copy must fail, not share the port
        httpd = ThreadingHTTPServer(("127.0.0.1", o.port), H)
    except OSError:
        sys.exit(f"Cổng {o.port} đang được dùng: dashboard có thể đã mở ở http://127.0.0.1:{o.port}")
    httpd.daemon_threads = True
    ENGINE = Engine(PIPELINES)
    ENGINE.recover()
    url = f"http://127.0.0.1:{o.port}"
    print(f"Dashboard: {url}  (Ctrl+C để tắt)", flush=True)
    if not o.no_browser:
        threading.Timer(.6, webbrowser.open, [url]).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        for slug in list(ENGINE.procs):
            ENGINE.stop(slug)


if __name__ == "__main__":
    main()
