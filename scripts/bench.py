"""Speed test against any OpenAI-compatible server.

usage: python3 scripts/bench.py LABEL BASE_URL MODEL OUTDIR [--runs 3] [--extra JSON]

Sends the same prompt (about 2,000 tokens in, up to 500 out) once cold and
RUNS times warm, streaming. Records time to first token (any token, thinking
included), prefill and decode tokens/s, and writes OUTDIR/LABEL.json.
"""
import argparse
import json
import time
import urllib.request
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SOURCE = LAB / "tasks/orders-service/base/orders/report.py"


def prompt() -> str:
    # a fresh first line every call, so no server can reuse a cached prompt
    code = SOURCE.read_text()[:7600]  # about 2,000 tokens
    return (f"Request {time.time_ns()}. Here is part of a Python module.\n\n```python\n" + code +
            "\n```\n\nExplain what this module does, section by section, in about 400 words.")


def one(base, model, extra):
    body = {"model": model, "messages": [{"role": "user", "content": prompt()}],
            "max_tokens": 500, "temperature": 0, "stream": True,
            "stream_options": {"include_usage": True}, **extra}
    req = urllib.request.Request(base.rstrip("/") + "/v1/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "Authorization": "Bearer local"})
    t0 = time.perf_counter()
    first = None
    usage = {}
    chunks = 0
    with urllib.request.urlopen(req, timeout=900) as r:
        for raw in r:
            line = raw.decode().strip()
            if not line.startswith("data:") or line == "data: [DONE]":
                continue
            d = json.loads(line[5:])
            if d.get("usage"):
                usage = d["usage"]
            for ch in d.get("choices", []):
                delta = ch.get("delta", {})
                if any(delta.get(k) for k in ("content", "reasoning_content", "reasoning")):
                    chunks += 1
                    if first is None:
                        first = time.perf_counter()
    end = time.perf_counter()
    out_tokens = usage.get("completion_tokens") or chunks
    in_tokens = usage.get("prompt_tokens")
    ttft = (first or end) - t0
    gen = end - (first or end)
    return {"ttft_s": round(ttft, 2), "total_s": round(end - t0, 2),
            "prompt_tokens": in_tokens, "completion_tokens": out_tokens,
            "prefill_tps": round(in_tokens / ttft, 1) if in_tokens and ttft else None,
            "decode_tps": round((out_tokens - 1) / gen, 1) if gen > 0 and out_tokens > 1 else None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("label"); ap.add_argument("base"); ap.add_argument("model"); ap.add_argument("outdir")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--extra", default="{}", help="extra JSON fields for the request body")
    a = ap.parse_args()
    extra = json.loads(a.extra)
    out = {"label": a.label, "base": a.base, "model": a.model, "extra": extra}
    try:
        out["cold"] = one(a.base, a.model, extra)
        out["warm"] = [one(a.base, a.model, extra) for _ in range(a.runs)]
        med = lambda k: sorted(r[k] for r in out["warm"] if r[k] is not None)[len(out["warm"]) // 2] if out["warm"] else None
        out["median"] = {k: med(k) for k in ("ttft_s", "prefill_tps", "decode_tps", "completion_tokens")}
        out["ok"] = True
    except Exception as e:  # record the failure, keep going
        out["ok"] = False
        out["error"] = f"{type(e).__name__}: {e}"[:500]
    Path(a.outdir).mkdir(parents=True, exist_ok=True)
    (Path(a.outdir) / f"{a.label}.json").write_text(json.dumps(out, indent=2))
    print(json.dumps({k: out.get(k) for k in ("label", "ok", "median", "error")}))


if __name__ == "__main__":
    main()
