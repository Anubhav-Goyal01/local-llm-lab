"""Follow the newest Claude Code run as readable, colored lines.
usage: python3 scripts/watch.py [RUNS_DIR]   (Ctrl-C to stop)"""
import json, sys, time
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "runs")

RESET, BOLD, DIM = "\033[0m", "\033[1m", "\033[2m"
RED, GREEN, YELLOW, BLUE, MAGENTA, CYAN, WHITE = (f"\033[{n}m" for n in (31, 32, 33, 34, 35, 36, 97))
TOOL = {
    "Read": (BLUE, "read "),
    "Grep": (MAGENTA, "grep "),
    "Glob": (MAGENTA, "glob "),
    "Edit": (YELLOW, "edit "),
    "Write": (YELLOW, "write"),
    "Bash": (GREEN, "run  "),
}


def line(t, color, label, text):
    text = " ".join(str(text).split())  # one line, no newlines
    print(f"{DIM}{float(t):7.1f}s{RESET}  {color}{BOLD}{label}{RESET}  {color}{text[:220]}{RESET}")


def show(t, d):
    kind = d.get("type")
    if kind == "assistant":
        for c in d["message"].get("content", []):
            if c.get("type") == "text" and c["text"].strip():
                line(t, CYAN, "model", c["text"])
            elif c.get("type") == "tool_use":
                color, label = TOOL.get(c["name"], (WHITE, c["name"][:5].ljust(5)))
                i = c["input"]
                arg = i.get("command") or i.get("file_path") or i.get("pattern") or i.get("path") or ""
                line(t, color, label, arg)
    elif kind == "user":
        for c in d["message"].get("content", []):
            if isinstance(c, dict) and c.get("is_error"):
                line(t, RED, "error", c.get("content"))
    elif kind == "result":
        line(t, WHITE, "done ", f"{d.get('num_turns')} turns, {d.get('duration_ms', 0) / 1000:.0f} s")


def verdict(run_dir):
    f = run_dir / "check.json"
    if not f.exists():
        return False
    try:
        r = json.loads(f.read_text())
    except json.JSONDecodeError:
        return False
    color, word = (GREEN, "PASS") if r["pass"] else (RED, "FAIL")
    failed = [k for k, v in r["checks"].items() if not v]
    print(f"\n  {color}{BOLD}{word}{RESET}  {r['task']}" + (f"  {RED}failed: {', '.join(failed)}{RESET}" if failed else ""))
    return True


def newest():
    files = list(root.glob("**/stream.jsonl"))
    return max(files, key=lambda p: p.stat().st_mtime) if files else None


current, pos, judged = None, 0, True
while True:
    f = newest()
    if f and f != current:
        if current and not judged:
            judged = verdict(current.parent)
        current, pos, judged = f, 0, False
        print(f"\n{BOLD}{WHITE}=== {f.parent.relative_to(root)} ==={RESET}")
    if current:
        with open(current) as fh:
            fh.seek(pos)
            for raw in fh:
                if "\t" in raw:
                    t, j = raw.split("\t", 1)
                    try:
                        show(t, json.loads(j))
                    except (json.JSONDecodeError, ValueError):
                        pass
            pos = fh.tell()
        if not judged:
            judged = verdict(current.parent)
    sys.stdout.flush()
    time.sleep(2)
