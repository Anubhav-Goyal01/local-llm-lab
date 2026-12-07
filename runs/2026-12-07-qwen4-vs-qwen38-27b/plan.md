# Qwen4-35B-A3B vs Qwen3.8-27B, M5 Pro 48GB

Question: on a 48GB Mac, does Qwen4-35B-A3B replace Qwen3.8-27B inside Claude Code?

Machine: [M5 Pro, 48GB](../../machines/m5-pro-48gb.md)

## Tier 1: speed, every app and copy that loads

Same prompt everywhere (about 2,000 tokens in, about 500 out), run 3 times, median kept.

Recorded per setup: load time, peak memory, time to first token, prefill tok/s, decode tok/s, or the error if it fails to load.

| App / server | Qwen4 copies | 27B copy |
|---|---|---|
| Ollama | `qwen4` (default), `qwen4:35b-a3b-q4_K_M`, `qwen4:35b-a3b-nvfp4` | default |
| llama.cpp (llama-server) | Unsloth UD-Q4_K_XL, UD-IQ4_XS, Q6_K; bartowski IQ4_XS | Unsloth UD-Q4_K_XL |
| LM Studio | GGUF (Unsloth UD-Q4_K_XL), MLX 4-bit | GGUF, MLX 4-bit |
| oMLX | mlx-community 4-bit text | MLX 4-bit |
| vllm-metal | mlx-community 4-bit text | - |
| Unsloth Studio | UD-Q4_K_XL | - |
| mlx-lm / mlx-vlm server | mlx-community 4-bit text | - |

Not tested: Jan, Msty, Docker Model Runner (no Claude Code path, same engines underneath).

## Tier 2: settings, on the fastest working Qwen4 setup

One change at a time against the default:

- reasoning effort: off, low, high (default), xhigh
- MTP (speculative decoding): on, off
- phrase table: read from SSD (default) vs loaded into memory
- KV cache: f16 vs q8_0
- context: 32K, 64K, 128K

Recorded: same as tier 1, plus pass/fail on 2 of the tasks for reasoning effort.

## Tier 3: Claude Code, 5 tasks

Tasks live in `tasks/`, each a small project with a failing check:

1. bug fix
2. small script from a description
3. refactor without changing behaviour
4. write tests for untested code
5. change across several files

Setups: the best working setup from each of Ollama, llama.cpp, LM Studio and one MLX server, for both models. 8 setups x 5 tasks.

Claude Code runs headless (`claude -p`), same version, same permissions, fresh copy of the task repo each run.

Recorded per run: time to first reply, total time, pass/fail from `check.sh`, number of turns, peak memory, full transcript.

## Fixed for every run

- context 64K unless the row says otherwise
- nothing else running on the machine
- app versions written below before the first run

## Versions

(filled in at install)
