# Notes from the night run

What changed during the run, so every number can be read correctly.

- t4-refactor, ollama-default r1: first attempt failed only because `rm` and `git rm` were both blocked by the runner's allowed tools. Kept as `r1-blocked-rm`. `git rm` was then allowed and r1 rerun; every later run had `git rm`.
- t4-refactor, llama-qwen4-UD-Q4_K_XL r1: FAIL on `is_package`. The split itself was correct (suite, imports, output identical). The model tried plain `rm` three times (not allowed), never `git rm` (allowed), and ended by asking for approval to delete `orders/report.py`.
- t4-refactor, ollama-default-27b r3: hidden checks pass, but Claude Code hit the 30-minute limit before its final message (`yes*` in RESULTS.md).
- Speed tests: the first Ollama runs reused a cached prompt (prefill read as 16,000+ tok/s). Moved to `tier1/cached-prompt/`; every speed test since starts with a unique line.
- Three runner bugs made llama.cpp, oMLX and mlx-vlm look like load failures: a loop variable named `path` overwrote PATH, the wait helper returned failure after any wait, and oMLX model ids differ from folder names. Those results are in `tier1/bad-path/` and are not real.
- mlx-vlm 0.8.3 does fail for real: it cannot load mlx-community Qwen4-35B-A3B-4bit-text ("Received 2268 parameters not in model").
- Run order was changed twice during the night (speed tests before the 27B's second and third sets; settings round before the slow 27B setups). Runs themselves are unchanged.
