# Ollama qwen4 tags recheck (2026-12-09)

Same Mac, same Ollama 0.40.21, same server settings as the 12-07 night (64K context, 30 min keep-alive).
- q4_K_M coding jobs r2 and r3 written into ../2026-12-07-qwen4-vs-qwen38-27b/tier3/ollama-q4km/ (r1 was 12-07).
- Speed recheck of both tags, 3 runs each, in this folder.

## What `qwen4` (latest) is
- ollama.com/library/qwen4/tags (12-09): latest = 35b-a3b (digest 459a8d86cc84, 36-37GB). Only nvfp4 and mlx-bf16 carry an "MLX" badge. Page names no engine for latest.
- `ollama show qwen4` on this Mac: quantization nvfp4, runner mlx, available runners mlx:sha256:8669a5d169d3 and llamacpp:sha256:2590105c1e3f.
- 2590105c1e3f is the q4_K_M tag's digest. A plain registry request for library/qwen4:latest (no client headers) returns the q4_K_M GGUF manifest, runner llamacpp.
- So latest carries both builds and this Mac picked MLX. What a Windows/Linux machine picks is not tested here (no such machine). Requests with an Ollama client user agent got UNAUTHORIZED; not pursued.

## Results (15:08)
- q4_K_M coding jobs, r1-r3: 21 of 24 pass, median 6.1 min. Default tag (12-07): 24 of 24, median 3.9 min.
- Per-job medians, default vs q4_K_M (min): t1 2.7/4.1, t2 2.0/6.2, t3 1.4/3.4, t4 6.8/11.4, t5 3.5/4.4, t6 5.3/10.6, t7 10.3/13.3, t8 17.6/17.3.
- Same-day speed (3 warm runs, median): default 1,310 tok/s reading, 54.3 writing, 1.55 s first token; q4_K_M 760 reading, 46.3 writing, 2.68 s. Both lower than 12-07 (1,949/66.5 and 950/57.0); the ratio holds (reading 1.7-2.1x, writing ~1.17x). Chrome and Cursor were open today.

## The "128000 output token maximum" endings are a full context window, not a runaway reply
- 7 q4_K_M runs end with Claude Code's "exceeded the 128000 output token maximum" (t4 r3, t7 r1-r3, t8 r1-r3); 3 of them failed the checks (t4 r3, t7 r2, t7 r3). The others had already finished the work.
- In each, the last model reply is one short thinking line with 0 output tokens; the error lands in the same second. Whole-run output was 21-34K tokens.
- Peak conversation size in q4_K_M runs: 57-64K tokens, right at Ollama's 65,536 context (OLLAMA_CONTEXT_LENGTH=65536; ollama-serve.log shows n_ctx = 65536 for the llama.cpp runner). So the reply had no room left and Claude Code read that stop as a max-tokens error.
- The default tag (MLX runner) also reports 65,536 context in `ollama ps`, yet its runs reached 68-116K tokens with no error. The MLX runner did not stop at the 64K setting. Not checked whether it truncates.
- So the pass-rate gap comes from the context setting acting differently per runner, not from answer quality. Fair rerun: q4_K_M with OLLAMA_CONTEXT_LENGTH=131072 on t4, t7, t8.

## 128K rerun (15:14-17:42), q4_K_M, OLLAMA_CONTEXT_LENGTH=131072 (ollama ps: 131072, llamacpp)
| Job | 64K pass | 64K cap errors | 128K pass | 128K cap errors | 128K median min | 128K peak context |
|---|---|---|---|---|---|---|
| t4 | 2/3 | 1 | 3/3 | 0 | 11.7 | 62K |
| t7 | 1/3 | 3 | 3/3 | 0 | 16.3 | 84K |
| t8 | 3/3 | 3 | 3/3 | 0 | 20.1 | 97K |
- With room, t7 and t8 grew to 84K and 97K tokens, past the old 64K wall. Every run passed, no cap error.
- Full q4_K_M set (t1-t3, t5, t6 from 64K runs, which never hit the cap; t4, t7, t8 at 128K): 24 of 24 pass, median 6.5 min (mean 9.5). Default tag: 24 of 24, median 3.9 min (mean 6.5).
- t8 r3 took 29.7 min, close to the 30-min limit.
- Default tag on the same three jobs (12-07): 9/9, medians 6.9 / 10.3 / 17.6 min.
