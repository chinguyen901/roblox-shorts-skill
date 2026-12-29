"""One headless Claude Code session per stage: fresh context, file tools only, tokens recorded."""
import json
import threading

import util

TOOLS = "Read,Write,Edit,Glob,Grep"
ACTION = {"Read": "Đang đọc", "Write": "Đang viết", "Edit": "Đang sửa", "Glob": "Đang tìm file", "Grep": "Đang tìm trong"}


def run(prompt, model, cwd, on_activity, register):
    """Returns (ok, error, usage). on_activity(text) gets short progress lines; register(proc) lets the engine stop it."""
    cmd = [util.config()["claude"], "-p", "--model", model, "--output-format", "stream-json", "--verbose",
           "--tools", TOOLS, "--strict-mcp-config", "--disable-slash-commands", "--setting-sources", "project",
           "--permission-mode", "acceptEdits", "--no-session-persistence"]
    try:
        p = util.popen(cmd, cwd=str(cwd), env=util.child_env(), stdin=util.subprocess.PIPE, stderr=util.subprocess.PIPE)
    except OSError as e:
        return False, f"Không chạy được Claude Code: {e}", None
    register(p)
    err = []
    t = threading.Thread(target=lambda: err.extend(p.stderr), daemon=True)
    t.start()
    p.stdin.write(prompt)
    p.stdin.close()
    result, denied = None, []
    for line in p.stdout:
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if ev.get("type") == "assistant":
            for block in ev.get("message", {}).get("content", []):
                if block.get("type") == "tool_use":
                    inp = block.get("input", {})
                    target = str(inp.get("file_path") or inp.get("pattern") or "").replace("\\", "/").split("/")[-1]
                    on_activity(f"{ACTION.get(block.get('name'), block.get('name'))} {target}".strip())
                elif block.get("type") == "text" and block.get("text", "").strip():
                    on_activity(block["text"].strip().splitlines()[0][:160])
        elif ev.get("type") == "result":
            result = ev
    p.wait()
    t.join(2)
    util.release(p)
    if result is None:
        return False, ("".join(err).strip() or f"Claude dừng (mã {p.returncode})")[-600:], None
    usage = {"in": 0, "out": 0, "cache_read": 0, "cache_write": 0, "cost": result.get("total_cost_usd") or 0}
    for m in (result.get("modelUsage") or {}).values():
        usage["in"] += m.get("inputTokens", 0)
        usage["out"] += m.get("outputTokens", 0)
        usage["cache_read"] += m.get("cacheReadInputTokens", 0)
        usage["cache_write"] += m.get("cacheCreationInputTokens", 0)
    if result.get("is_error") or result.get("subtype") not in (None, "success"):
        return False, str(result.get("result") or result.get("subtype"))[-600:], usage
    return True, "", usage
