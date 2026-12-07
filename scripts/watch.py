"""Follow the newest Claude Code run as readable lines.
usage: python3 scripts/watch.py [RUNS_DIR]   (Ctrl-C to stop)"""
import json, sys, time
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "runs")


def newest():
    files = list(root.glob("**/stream.jsonl"))
    return max(files, key=lambda p: p.stat().st_mtime) if files else None


def show(t, d):
    kind = d.get("type")
    if kind == "assistant":
        for c in d["message"].get("content", []):
            if c.get("type") == "text" and c["text"].strip():
                print(f"{t:>7}s  model: {c['text'].strip()[:300]}")
            elif c.get("type") == "tool_use":
                arg = c["input"].get("command") or c["input"].get("file_path") or c["input"].get("pattern") or ""
                print(f"{t:>7}s  {c['name']}: {str(arg)[:200]}")
    elif kind == "user":
        for c in d["message"].get("content", []):
            if isinstance(c, dict) and c.get("is_error"):
                print(f"{t:>7}s    error: {str(c.get('content'))[:200]}")
    elif kind == "result":
        print(f"{t:>7}s  DONE, {d.get('num_turns')} turns")


current, pos = None, 0
while True:
    f = newest()
    if f and f != current:
        current, pos = f, 0
        print(f"\n=== {f.parent.relative_to(root)} ===")
    if current:
        with open(current) as fh:
            fh.seek(pos)
            for line in fh:
                if "\t" in line:
                    t, j = line.split("\t", 1)
                    try:
                        show(t, json.loads(j))
                    except json.JSONDecodeError:
                        pass
            pos = fh.tell()
    sys.stdout.flush()
    time.sleep(2)
