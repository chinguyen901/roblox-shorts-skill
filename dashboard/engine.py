"""Job engine: one project's pipeline runs at a time; state lives in <project>/dash.json."""
import queue
import threading
import time
import traceback
from collections import deque
from pathlib import Path

import claude_run
import util


class Failed(Exception):
    pass


class Stopped(Exception):
    pass


class Stage:
    def __init__(self, sid, label, kind, run=None, prompt=None, check=None, model_key=None):
        self.id, self.label, self.kind = sid, label, kind          # kind: claude | local | gate
        self.run, self.prompt, self.check = run, prompt, check
        self.model_key = model_key or sid


def passed_by(stages, records):
    """Stages added to the program after a film was already past them: no record, but a later stage ran."""
    ran = [i for i, s in enumerate(stages) if records.get(s.id, {}).get("status") not in (None, "pending", "skipped")]
    return {s.id for s in stages[:max(ran, default=0)] if s.id not in records}


class Project:
    def __init__(self, path):
        self.dir = Path(path)
        self.slug = self.dir.name
        self.file = self.dir / "dash.json"

    def load(self):
        return util.rjson(self.file, {}) or {}

    def update(self, fn):
        with util.LOCK:
            s = self.load()
            fn(s)
            util.wjson(self.file, s)
            return s

    def stage_set(self, sid, **kw):
        self.update(lambda s: s.setdefault("stages", {}).setdefault(sid, {}).update(kw))


class Ctx:
    """What a stage may do."""

    def __init__(self, engine, project, stage):
        self.engine, self.p, self.stage = engine, project, stage
        self.cfg = util.config()

    @property
    def state(self):
        return self.p.load()

    def log(self, text, level="info"):
        self.engine.log(self.p, self.stage.id, text, level)

    def alive(self):
        if self.p.slug in self.engine.stopping:
            raise Stopped()

    def progress(self, done, total, unit=""):
        self.engine.live.setdefault(self.p.slug, {})["progress"] = {"done": done, "total": total, "unit": unit}

    def spawn(self, cmd, cwd):
        self.alive()
        proc = util.popen([str(c) for c in cmd], cwd=str(cwd), env=util.child_env())
        with util.LOCK:
            self.engine.procs.setdefault(self.p.slug, []).append(proc)
        return proc

    def command(self, cmd, cwd, on_line=None, quiet=False):
        """Run a local tool to the end. Returns its output; raises Failed with the last lines."""
        proc = self.spawn(cmd, cwd)
        tail = deque(maxlen=25)
        out = []
        for line in proc.stdout:
            line = line.rstrip()
            if not line:
                continue
            tail.append(line)
            out.append(line)
            if on_line and on_line(line):
                continue
            if not quiet and not line.startswith(("Fra:", "Blender ", "Read prefs")) and "| Saved:" not in line:
                self.log(line[:300])
        proc.wait()
        util.release(proc)
        self.alive()
        if proc.returncode:
            raise Failed("\n".join(tail) or f"mã lỗi {proc.returncode}")
        return "\n".join(out)

    # --- Claude, with the model routing rule ------------------------------------------------
    def claude(self, model_key, prompt_fn, check):
        """prompt_fn(feedback) -> prompt; check() -> None when the output is good, else what is wrong."""
        m = util.models()
        tiers = m["tiers"]
        base = m["stages"][model_key]["model"]
        plan = [base] * m["attempts_before_escalation"]
        if tiers.index(base) + 1 < len(tiers):
            plan.append(tiers[tiers.index(base) + 1])
        feedback = ""
        for n, model in enumerate(plan, 1):
            self.alive()
            if model != base:
                note = f"Nâng model {base} → {model} sau {n - 1} lần chưa đạt"
                self.log(note, "warn")
                self.p.update(lambda s: s.setdefault("escalations", []).append(
                    {"stage": self.stage.id, "from": base, "to": model, "t": time.time()}))
            self.p.stage_set(self.stage.id, model=model, attempt=n)
            self.log(f"Gọi Claude ({model}), lần {n}")

            def register(proc):
                with util.LOCK:
                    self.engine.procs.setdefault(self.p.slug, []).append(proc)

            ok, err, usage = claude_run.run(prompt_fn(feedback), model, self.p.dir, lambda t: self.log(t, "claude"), register)
            if usage:
                self.p.update(lambda s: s.setdefault("usage", []).append(
                    {"stage": self.stage.id, "model": model, "t": time.time(), **usage}))
            self.alive()
            if not ok and usage is None:            # not signed in, no network: a bigger model will not help
                raise Failed(err)
            problem = err if not ok else check()
            if not problem:
                return
            feedback = str(problem)[-2500:]
            self.log(f"Chưa đạt: {feedback.splitlines()[-1][:200]}", "warn")
        raise Failed(f"Vẫn chưa đạt sau {len(plan)} lần, cần bạn xem:\n{feedback}")


class Engine:
    def __init__(self, pipelines):
        self.pipelines = pipelines                  # name -> module with STAGES, DIR, scenes(), approve()
        self.queue = queue.Queue()
        self.queued = []
        self.active = None
        self.stopping = set()
        self.procs = {}
        self.live = {}                              # slug -> {"progress":…, "workers":…, "eta":…}
        self.logs = {}                              # slug -> deque of events
        threading.Thread(target=self._worker, daemon=True).start()

    # --- projects ---------------------------------------------------------------------------
    def root(self, pipeline):
        return Path(util.config()["workspace"]) / self.pipelines[pipeline].DIR

    def projects(self):
        out = []
        for name in self.pipelines:
            root = self.root(name)
            if root.is_dir():
                out += [Project(d) for d in root.iterdir() if (d / "dash.json").is_file()]
        return out

    def project(self, slug):
        if not util.SLUG.fullmatch(slug or ""):
            raise ValueError("mã dự án không hợp lệ")
        for name in self.pipelines:
            d = self.root(name) / slug
            if (d / "dash.json").is_file():
                return Project(d)
        raise ValueError("không có dự án này")

    def pipeline(self, p):
        return self.pipelines[p.load()["pipeline"]]

    def recover(self):
        """A stage marked running belongs to a server that is gone."""
        for p in self.projects():
            def fix(s):
                for st in s.get("stages", {}).values():
                    if st.get("status") == "running":
                        st["status"] = "stopped"
            p.update(fix)

    # --- log --------------------------------------------------------------------------------
    def log(self, p, stage, text, level="info"):
        ev = {"t": time.time(), "stage": stage, "level": level, "text": text}
        self.events(p).append(ev)
        with util.LOCK, open(p.dir / "dash.log", "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%H:%M:%S')} [{stage}] {text}\n")

    def events(self, p):
        return self.logs.setdefault(p.slug, deque(maxlen=200))

    # --- control ----------------------------------------------------------------------------
    def start(self, slug):
        with util.LOCK:
            if slug == self.active or slug in self.queued:
                return
            self.stopping.discard(slug)
            self.queued.append(slug)
            self.queue.put(slug)

    def stop(self, slug):
        with util.LOCK:
            if slug in self.queued:
                self.queued.remove(slug)
            if slug == self.active:
                self.stopping.add(slug)
                procs = list(self.procs.get(slug, []))
            else:
                procs = []
        for proc in procs:
            util.kill(proc)

    def busy(self, slug):
        return slug == self.active or slug in self.queued

    def reset(self, p, ids):
        """Put these stages back to pending, keeping time and token history."""
        def fn(s):
            for sid in ids:
                st = s.get("stages", {}).get(sid)
                if st and st.get("status") != "skipped":
                    st.update(status="pending", error=None)
        p.update(fn)

    def _worker(self):
        while True:
            slug = self.queue.get()
            with util.LOCK:
                if slug not in self.queued:
                    continue
                self.queued.remove(slug)
                self.active = slug
                self.procs[slug] = []
            try:
                self._run(self.project(slug))
            except Exception:
                traceback.print_exc()
            finally:
                with util.LOCK:
                    self.active = None
                    self.stopping.discard(slug)
                    self.procs.pop(slug, None)
                self.live.pop(slug, None)

    def _run(self, p):
        stages = self.pipeline(p).STAGES
        old = passed_by(stages, p.load().get("stages", {}))
        for stage in stages:
            st = p.load().get("stages", {}).get(stage.id, {})
            if stage.id in old or st.get("status") in ("done", "skipped"):
                continue
            if stage.kind == "gate":
                p.stage_set(stage.id, status="waiting", since=time.time())
                self.log(p, stage.id, f"Chờ bạn duyệt: {stage.label}", "warn")
                return
            ctx = Ctx(self, p, stage)
            t0 = time.time()
            before = st.get("seconds", 0)
            p.stage_set(stage.id, status="running", started=t0, error=None)
            self.live[p.slug] = {}
            self.log(p, stage.id, f"Bắt đầu: {stage.label}")
            status, error = "done", None
            try:
                ctx.alive()
                if stage.kind == "claude":
                    if stage.run:
                        stage.run(ctx)
                    else:
                        ctx.claude(stage.model_key, lambda fb: stage.prompt(ctx, fb), lambda: stage.check(ctx))
                else:
                    stage.run(ctx)
            except Stopped:
                status = "stopped"
            except Failed as e:
                status, error = "failed", str(e)[-3000:]
            except Exception as e:
                traceback.print_exc()
                status, error = "failed", f"{type(e).__name__}: {e}"
            finally:
                for proc in self.procs.get(p.slug, []):       # a failed worker must not leave the others running
                    util.kill(proc)
                    util.release(proc)
                self.procs[p.slug] = []
            p.stage_set(stage.id, status=status, error=error, seconds=round(before + time.time() - t0, 1), ended=time.time())
            self.log(p, stage.id, {"done": "Xong", "stopped": "Đã dừng", "failed": f"Lỗi: {error}"}[status],
                     "error" if status == "failed" else "info")
            if status != "done":
                return
