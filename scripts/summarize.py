"""Results table from a run folder.

usage: python3 scripts/summarize.py runs/2026-12-07-qwen4-vs-qwen38-27b
Writes RESULTS.md in that folder and prints it.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

run_dir = Path(sys.argv[1])
TASKS = ["t1-symptom", "t2-since", "t3-ci", "t4-refactor", "t5-tests", "t6-rounding", "t7-format", "t8-speed"]
WHITELIST_HINTS = ("requires approval", "can't be checked", "can hide arguments", "multiple operations",
                   "was blocked", "permission")


def stream_stats(f: Path):
    first, turns, blocked, real = None, None, 0, 0
    for raw in f.open():
        if "\t" not in raw:
            continue
        t, j = raw.split("\t", 1)
        try:
            d = json.loads(j)
        except json.JSONDecodeError:
            continue
        if d.get("type") == "assistant" and first is None:
            first = float(t)
        if d.get("type") == "result":
            turns = d.get("num_turns") or 0
        if d.get("type") == "user":
            for c in d["message"].get("content", []):
                if isinstance(c, dict) and c.get("is_error"):
                    text = str(c.get("content"))
                    if any(h in text for h in WHITELIST_HINTS):
                        blocked += 1
                    else:
                        real += 1
    return first, turns, blocked, real


def finished(turns):
    return turns is not None


def peak(f: Path):
    used, swap = 0.0, 0.0
    if f.exists():
        for line in f.read_text().splitlines():
            parts = line.split(",")
            if len(parts) >= 3:
                try:
                    used, swap = max(used, float(parts[1])), max(swap, float(parts[2]))
                except ValueError:
                    pass
    return used, swap


runs = defaultdict(dict)  # setup -> (task, run) -> stats
for check in sorted((run_dir / "tier3").glob("*/*/r[0-9]/check.json")):
    d = check.parent
    setup, task, rid = d.parent.parent.name, d.parent.name, d.name
    c = json.loads(check.read_text())
    meta = json.loads((d / "meta.json").read_text())
    first, turns, blocked, real = stream_stats(d / "stream.jsonl")
    used, swap = peak(d / "mem.csv")
    runs[setup][(task, rid)] = dict(passed=c["pass"], timed_out=turns is None, failed=[k for k, v in c["checks"].items() if not v],
                                     wall=meta["wall_s"], first=first, turns=turns, blocked=blocked,
                                     real=real, used=used, swap=swap)

out = ["# Results", "", "## Claude Code tasks", "",
       "Pass count per task across runs; time is the median wall time in minutes.", ""]
header = "| Setup | " + " | ".join(t.split("-")[0] for t in TASKS) + " | Total | Median min | Peak GB | Max swap GB |"
out += [header, "|" + "---|" * (len(TASKS) + 5)]
for setup, r in sorted(runs.items()):
    cells, total, n = [], 0, 0
    for t in TASKS:
        rs = [v for (task, _), v in r.items() if task == t]
        p = sum(v["passed"] for v in rs)
        total, n = total + p, n + len(rs)
        cells.append(f"{p}/{len(rs)}" if rs else "-")
    walls = sorted(v["wall"] for v in r.values())
    med = walls[len(walls) // 2] / 60 if walls else 0
    used = max(v["used"] for v in r.values())
    swap = max(v["swap"] for v in r.values()) / 1024
    out.append(f"| {setup} | " + " | ".join(cells) + f" | {total}/{n} | {med:.1f} | {used:.1f} | {swap:.1f} |")

out += ["", "## Every run", "", "| Setup | Task | Run | Pass | Failed checks | Min | First reply s | Turns | Blocked | Errors |",
        "|---|---|---|---|---|---|---|---|---|---|"]
# Pass "yes*" = the hidden checks pass but Claude Code hit the 30-minute limit before finishing
for setup, r in sorted(runs.items()):
    for (task, rid), v in sorted(r.items()):
        out.append(f"| {setup} | {task} | {rid} | {('yes*' if v['timed_out'] else 'yes') if v['passed'] else 'no'} | {', '.join(v['failed'])} | "
                   f"{v['wall'] / 60:.1f} | {v['first'] or 0:.0f} | {v['turns'] if v['turns'] is not None else 'limit'} | {v['blocked']} | {v['real']} |")

for tier in ("tier1", "tier2"):
    files = sorted((run_dir / tier).glob("*.json"))
    if not files:
        continue
    out += ["", f"## {'Speed' if tier == 'tier1' else 'Settings'}", "",
            "| Setup | Loads | First token s | Prefill tok/s | Decode tok/s | Peak GB | Note |", "|---|---|---|---|---|---|---|"]
    for f in files:
        d = json.loads(f.read_text())
        m = d.get("median") or {}
        used, _ = peak(f.parent / f"{f.stem}.mem.csv")
        out.append(f"| {d['label']} | {'yes' if d.get('ok') else 'no'} | {m.get('ttft_s', '')} | {m.get('prefill_tps', '')} | "
                   f"{m.get('decode_tps', '')} | {used:.1f} | {(d.get('error') or '')[:80]} |")

text = "\n".join(out) + "\n"
(run_dir / "RESULTS.md").write_text(text)
print(text)
