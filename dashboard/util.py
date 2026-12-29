"""Shared helpers: paths, config, JSON files, child processes, machine health."""
import ctypes
import json
import os
import re
import shutil
import subprocess
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
NT = os.name == "nt"
LOCK = threading.RLock()
SLUG = re.compile(r"[a-z0-9][a-z0-9-]{0,50}")


def rjson(p, default=None):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return default


def wjson(p, data):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(f"{p.name}.{threading.get_ident()}.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    for attempt in range(20):          # Windows refuses the swap while a reader has the file open
        try:
            os.replace(tmp, p)
            return
        except PermissionError:
            time.sleep(.05)
    os.replace(tmp, p)


def config():
    """Defaults, overridden by dashboard/config.local.json (not in git)."""
    kit = rjson(Path.home() / ".roblox-story-kit.json", {}) or {}
    ws = Path(kit.get("workspace") or "D:/RobloxStories")
    c = {
        "workspace": str(ws),
        "kit_python": kit.get("python") or str(ws / ".venv" / ("Scripts/python.exe" if NT else "bin/python")),
        "ctc_dir": str(ws / "models/ctc/sherpa-onnx-nemo-ctc-en-citrinet-512"),
        "system_python": "py -3.12" if NT else "python3",
        "voice_paths": str(SKILL.parent / "shorts-studio-v8/shorts-studio/voice_paths.json"),
        "roles": str(SKILL.parent / "Voices/roles.json"),
        "cast": str(SKILL.parent / "Cast01/Cast.blend"),
        "classic_example": str(SKILL.parent / "Film01"),
        "claude": "claude",
        "min_free_ram_gb": 2.0,
        "min_free_disk_gb": 3.0,
    }
    c.update(rjson(HERE / "config.local.json", {}) or {})
    return c


def models():
    return rjson(HERE / "models.json")


def refresh_path():
    """A double-clicked .bat can miss tools installed after Explorer started (winget ffmpeg, Claude Code)."""
    parts = os.environ.get("PATH", "").split(os.pathsep)
    extra = [str(Path.home() / ".local/bin")]
    if NT:
        import winreg
        for root, key in ((winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"),
                          (winreg.HKEY_CURRENT_USER, "Environment")):
            try:
                with winreg.OpenKey(root, key) as k:
                    extra += os.path.expandvars(winreg.QueryValueEx(k, "Path")[0]).split(";")
            except OSError:
                pass
        extra.append(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Links"))
    os.environ["PATH"] = os.pathsep.join(dict.fromkeys(x for x in parts + extra if x))


def child_env(**more):
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_CODE_SESSION_ID")}
    env.update(PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1", **more)
    return env


def blender():
    c = rjson(Path(config()["workspace"]) / "config.json", {}) or {}
    if c.get("blender") and Path(c["blender"]).is_file():
        return c["blender"]
    found = shutil.which("blender")
    if found:
        return found
    roots = sorted(Path(os.environ.get("ProgramFiles", "C:/Program Files")).glob("Blender Foundation/Blender*/blender.exe"))
    return str(roots[-1]) if roots else None


# ---- child processes: everything we start dies with the server ----------------------------
_JOB = None
PROCS = set()


def _kill_on_close_job():
    """Windows job object: when the server process ends, the system kills every child of the job."""
    from ctypes import wintypes as w
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateJobObjectW.restype = w.HANDLE

    class BASIC(ctypes.Structure):
        _fields_ = [("a", ctypes.c_int64), ("b", ctypes.c_int64), ("LimitFlags", w.DWORD), ("c", ctypes.c_size_t),
                    ("d", ctypes.c_size_t), ("e", w.DWORD), ("f", ctypes.c_size_t), ("g", w.DWORD), ("h", w.DWORD)]

    class EXT(ctypes.Structure):
        _fields_ = [("basic", BASIC), ("io", ctypes.c_uint64 * 6), ("m1", ctypes.c_size_t), ("m2", ctypes.c_size_t),
                    ("m3", ctypes.c_size_t), ("m4", ctypes.c_size_t)]

    job = k.CreateJobObjectW(None, None)
    info = EXT()
    info.basic.LimitFlags = 0x2000      # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    k.SetInformationJobObject(w.HANDLE(job), 9, ctypes.byref(info), ctypes.sizeof(info))
    return job


def popen(cmd, **kw):
    global _JOB
    kw.setdefault("stdout", subprocess.PIPE)
    kw.setdefault("stderr", subprocess.STDOUT)
    kw.setdefault("stdin", subprocess.DEVNULL)
    if NT:
        kw.setdefault("creationflags", subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW)
    else:
        kw.setdefault("start_new_session", True)
    p = subprocess.Popen(cmd, text=True, encoding="utf-8", errors="replace", bufsize=1, **kw)
    if NT:
        with LOCK:
            _JOB = _JOB or _kill_on_close_job()
        ctypes.WinDLL("kernel32").AssignProcessToJobObject(ctypes.c_void_p(_JOB), ctypes.c_void_p(int(p._handle)))
    with LOCK:
        PROCS.add(p)
    return p


def kill(p):
    """Stop a process we started, with its children (Blender, ffmpeg)."""
    if p.poll() is None:
        if NT:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
        else:
            import signal
            os.killpg(p.pid, signal.SIGTERM)


def release(p):
    with LOCK:
        PROCS.discard(p)


# ---- machine health ------------------------------------------------------------------------
def ram():
    if NT:
        class MS(ctypes.Structure):
            _fields_ = [("len", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in
                        ("total", "avail", "tp", "ap", "tv", "av", "ax")]
        m = MS()
        m.len = ctypes.sizeof(m)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return m.avail / 2**30, m.total / 2**30
    pages = os.sysconf("SC_PAGE_SIZE")
    return os.sysconf("SC_AVPHYS_PAGES") * pages / 2**30, os.sysconf("SC_PHYS_PAGES") * pages / 2**30


_cpu_last = None


def cpu():
    """CPU load in percent since the previous call (Windows), or None."""
    global _cpu_last
    if not NT:
        return None
    ft = [ctypes.c_ulonglong() for _ in range(3)]
    ctypes.windll.kernel32.GetSystemTimes(*(ctypes.byref(x) for x in ft))
    idle, kern, user = (x.value for x in ft)
    now = (idle, kern + user)
    last, _cpu_last = _cpu_last, now
    if not last or now[1] == last[1]:
        return None
    return round(100 * (1 - (now[0] - last[0]) / (now[1] - last[1])))


def disk_free(path):
    try:
        return shutil.disk_usage(path).free / 2**30
    except OSError:
        return 0
