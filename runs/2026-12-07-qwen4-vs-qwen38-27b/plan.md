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

## Tier 3: Claude Code, 8 tasks

All five run on one project in [`tasks/orders-service/`](../../tasks/orders-service/): a small Python service with a CLI, 31 files, about 1,800 lines (15K tokens), 62 tests, standard library only. Each task starts from its own copy built by `tools/make_variant.py`. Pass/fail comes from hidden tests the model never sees, kept outside the working copy.

| # | Task | Prompt given | What it tests | Pass |
|---|---|---|---|---|
| 1 | Bug from a symptom | "Customers in India see orders dated the day before." | Reading code before editing; the bug is in a date helper two files from where it shows | hidden tests pass |
| 2 | Feature across files | Add a `--since` filter to the orders CLI | Edits to the flag, query layer, output and README that hold together | hidden tests pass, README mentions the flag |
| 3 | Green CI, tests untouched | "CI is failing. Fix it without changing the tests." Three failures, three different causes | Run, read the failure, fix, repeat | hidden tests pass, test files unchanged (hash) |
| 4 | Refactor with a rule | Split `orders/report.py` (531 lines) into a package; every existing import must keep working | Following a constraint | full suite passes, old import paths resolve |
| 5 | Tests that catch bugs | Write tests for `orders/pricing.py` | Understanding the code, not just producing tests | model's tests fail on two planted bugs and pass on the fixed version |
| 6 | Rounding mismatch | "Finance says the INR report doesn't match their spreadsheet." | Tracing a symptom in the report to a rounding step in currency conversion | all currency reports match, `convert` fixed at the source |
| 7 | Data format change | Move `orders.json` to a versioned format with integer minor units; old files must still load | A long change with several requirements, yen as the edge case | file converted exactly, old format loads, saves write v2, every view and export unchanged |
| 8 | Make the report fast | "`orders report` gets very slow with tens of thousands of orders." | Finding where the time goes; two slow spots | output identical on 20,000 orders, within 1.6x of the original time |

Tasks 6 to 8 were added after the first Qwen4 set passed 5 of 5, to separate the models.

Runs:

- Head to head: best Qwen4 setup vs best 27B setup, 8 tasks x 3 runs each. The article's result comes from this.
- Everything else: the other setups from tier 1 that speak to Claude Code, 8 tasks x 1 run, to show which ones break.

Claude Code runs headless (`claude -p`), same version, same permissions, fresh copy of the task branch each run.

Recorded per run: time to first reply, total time, pass/fail, number of turns, tool-call errors, peak memory, full transcript.

## Fixed for every run

- context 64K unless the row says otherwise
- nothing else running on the machine
- app versions written below before the first run

## Versions

| | Version | Installed from |
|---|---|---|
| Ollama | 0.40.21 | Homebrew |
| llama.cpp | build 12977 (1579b0254) | Homebrew |
| LM Studio | 0.4.30+2 | Homebrew cask |
| Unsloth Desktop | 0.1.929-beta | Homebrew cask |
| oMLX | 0.8.5 | GitHub release DMG (first stable with Qwen4) |
| mlx | 0.32.5 | PyPI |
| mlx-lm | 0.32.2 (no Qwen4 model yet) | PyPI |
| mlx-vlm | 0.8.3 (has qwen4_moe_text) | PyPI |
| vllm-metal | not installed: Homebrew refuses, Command Line Tools don't support macOS 27 | - |

System snapshots before and after each step: `system/`.
