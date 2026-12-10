# Strata vs Ollama vs llama.cpp, Qwen4-35B-A3B, Claude Code jobs

Question: does Strata finish the same eight Claude Code jobs faster than Ollama's MLX tag on a 48GB M5 Pro?

## What Strata supports on this Mac (docs, 0.2.29)

- Qwen4-35B-A3B runs on the Mac engine (`strata-q4-lite` Metal, since 0.2.26; GGUF builds since 0.2.28). Tested by the project on one M5 Max only.
- Unsloth UD-Q4_K_XL is a supported build. We already have it (both shards, 34GB) and the MTP sidecar in the HF cache, so no model download.
- Anthropic API on `/v1/messages`, so Claude Code talks to it directly.
- MTP drafting is on by default. Mac context measured to 32K by the project; Qwen4 GGUF builds allow up to 1M.
- macOS 27.2 here, so the fast prompt kernels are on.

## Setups

| Label | Engine | File | Context |
| --- | --- | --- | --- |
| strata-ud-q4kxl | Strata Metal, defaults (MTP) | UD-Q4_K_XL | 131072 |
| strata-ud-q4kxl-nomtp | Strata Metal, drafting off | UD-Q4_K_XL | 131072 |
| llama-ud-q4kxl-128k | llama.cpp | UD-Q4_K_XL | 131072 |
| ollama-default (existing, 12-07) | Ollama MLX, `qwen4` | NVFP4 | dynamic |

Same file on Strata and llama.cpp, so that pair is engine against engine. The 12-08 llama.cpp run was at 64K and 1 run, so it is redone at 128K.

## Order (stop when morning comes)

1. Install Strata Terminal, point it at the cached files, start at 128K, vision off. Smoke: one short request, `bench.py` speed test with MTP on and off.
2. strata-ud-q4kxl: 8 jobs x 3.
3. llama-ud-q4kxl-128k: 8 jobs x 3.
4. strata-ud-q4kxl-nomtp: 8 jobs x 1.

Ollama is stopped while the other engines run. Clean CLAUDE_CONFIG_DIR as always.

## Not tonight

Other models on Strata (Qwen3.8-Flash-Next, Inkling-2-Mini): Flash-Next's packs need about 50GB and stream from the SSD on 48GB; both need new downloads and an Ollama counterpart to compare against. Scope separately.
