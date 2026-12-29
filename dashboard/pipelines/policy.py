"""The monetization gate (references/monetization.md) and the channel's episode log."""
import re
import shutil
import time
from pathlib import Path

import util
from engine import Stage, Stopped
from pipelines import common

CHECKS = ["original", "varied", "narrative", "creative", "ad_safe", "honest", "audience"]
MAX_OVERLAP = 0.2          # share of five-word runs a script may share with an approved one


def log_file():
    return Path(util.config()["workspace"]) / "channel" / "episodes.json"


def episodes():
    return util.rjson(log_file(), []) or []


def spoken(script):
    """The narration without headings, pauses and role codes."""
    rows = [r.strip() for r in script.splitlines() if r.strip() and not r.startswith(("#", "~"))]
    return " ".join(re.sub(r"^[NMDF] ", "", r) for r in rows)


def shingles(text):
    w = re.findall(r"[a-z0-9']+", text.lower())
    return {tuple(w[i:i + 5]) for i in range(len(w) - 4)}


def too_close(script, slug):
    mine = shingles(spoken(script))
    for e in episodes():
        if e.get("slug") != slug and mine:
            share = len(mine & shingles(e.get("script", ""))) / len(mine)
            if share > MAX_OVERLAP:
                return f"Trùng {share:.0%} lời với video đã duyệt “{e.get('title')}”"


def write_recent(folder):
    """What Claude is shown so a new film differs from the last ones."""
    rows = [f"- {e.get('title')}: " + ("; ".join(f"{k}={v}" for k, v in e.get("traits", {}).items()) or e.get("script", "")[:300])
            for e in episodes()[-5:]]
    (folder / "_ref").mkdir(exist_ok=True)
    (folder / "_ref/recent.md").write_text("# The last approved films (newest last)\n" + ("\n".join(rows) or "(none yet)") + "\n", encoding="utf-8")
    shutil.copyfile(util.SKILL / "references/monetization.md", folder / "_ref/monetization.md")


def verdict(folder):
    d = util.rjson(folder / "policy.json")
    return d if isinstance(d, dict) else None


def check_format(ctx):
    d = verdict(ctx.p.dir)
    got = {c.get("id"): c for c in (d or {}).get("checks", []) if isinstance(c, dict)}
    missing = [i for i in CHECKS if i not in got or not isinstance(got[i].get("pass"), bool)]
    if missing:
        return "policy.json needs \"checks\" with a true/false \"pass\" for: " + ", ".join(missing)
    if not isinstance(d.get("traits"), dict) or not isinstance(d.get("made_for_kids"), bool):
        return "policy.json needs \"traits\" (object) and \"made_for_kids\" (true/false)"


def back_to_script(ctx, why):
    """Nothing is produced from a script that fails: the user gets the script gate again."""
    ctx.log(why, "warn")
    ctx.p.stage_set("gate_script", status="waiting", since=time.time())
    ctx.p.update(lambda s: s.update(blocked=why))
    raise Stopped()


def run(ctx):
    script = ctx.engine.pipeline(ctx.p).script_of(ctx.p)
    (ctx.p.dir / "policy.json").unlink(missing_ok=True)
    close = too_close(script, ctx.p.slug)
    if close:
        back_to_script(ctx, close)
    write_recent(ctx.p.dir)
    name = "story.txt" if (ctx.p.dir / "story.txt").is_file() else "script.txt"
    ctx.claude("policy", lambda fb: common.prompt("policy.md", fb, script=name), lambda: check_format(ctx))
    d = verdict(ctx.p.dir)
    checks = {c["id"]: c for c in d["checks"]}
    (ctx.p.dir / "policy_gate.md").write_text(
        "".join(f"{'PASS' if checks[i]['pass'] else 'FAIL'} - {i}: {checks[i].get('why', '')}\n" for i in CHECKS), encoding="utf-8")
    fails = [f"{i}: {checks[i].get('why', '')}" for i in CHECKS if not checks[i]["pass"]]
    if fails:
        back_to_script(ctx, "Chưa đạt chính sách kiếm tiền.\n" + "\n".join(fails))
    ctx.p.update(lambda s: s.update(blocked=None))


def record(p, script):
    """Called when the user approves the final video."""
    d = verdict(p.dir) or {}
    with util.LOCK:
        items = [e for e in episodes() if e.get("slug") != p.slug]
        items.append({"slug": p.slug, "title": p.load().get("title"), "t": time.time(),
                      "traits": d.get("traits", {}), "script": spoken(script)})
        log_file().parent.mkdir(parents=True, exist_ok=True)
        util.wjson(log_file(), items)


STAGE = Stage("policy", "Kiểm chính sách", "claude", run=run)
