# Notes, 2026-12-09 night (started 23:50)

## Setup

- Strata Terminal 0.2.29 (Control 0.1.77), installed with the release's install.sh pinned to v0.2.29. Qwen4 Mac engine `strata-q4-lite` 0.1.77 macos-arm64-metal (3 MB), fetched by `strata launch`.
- Model: our cached Unsloth UD-Q4_K_XL (shard 1 24.7 GB, shard 2 11.5 GB). `strata scan` accepts it. Strata writes a 24.1 GB trunk view (`trunk40.gguf`) to its own folder at first start.
- Launch: `strata launch --model-path <UD-Q4_K_XL dir> --model ud-q4_k_xl --family qwen4-35b-a3b --context 128k --vision off --tune skip --port 8080 --no-api-key --mtp on --yes --no-tui`. Thinking on, effort high (Strata's defaults).
- macOS 27.2, M5 Pro 48 GB. Engine warns "0 MiB of VRAM free" at 128K; decode was normal.

## The draft layer catch

- Starting from your own files with drafting on Auto starts WITHOUT MTP. Strata's rule (setup.py qwen4_defer_drafter): a model whose files are already on disk does not fetch the draft layer unless you name it. `--drafting mtp` is read as DFlash2 and turns drafting off ("DFlash2 is for Qwen3.8-Flash-Next only"). `--mtp on` also did not fetch it from a `--model-path` start.
- On a Mac the UD build's draft layer is Strata's own `Qwen4-35B-A3B-MTP.strata` (357 MB, strata-engine/Qwen4-35B-A3B-Strata, sha256 33251c4b…, Qwen's 12-07 weights), converted to `prepared/UD-Q4_K_XL/mtp/mtp-q2_0.gguf` plus `mtp/rt/draft_vocab.bin`. Done by hand with Strata's own tools, then `strata launch --mtp on` picked it up: engine args `--mtp …/mtp/rt --spec 3`.
- (Also fetched by mistake: the CUDA route's 1.72 GB of BF16 MTP tensors from Qwen/Qwen4-35B-A3B. Deleted.)

## Speed test (bench.py, ~2,000-token prompt, 500 out, median of 2 warm; smoke/)

| Setup | Prompt tok/s | Decode tok/s | First token |
| --- | ---: | ---: | ---: |
| Strata, no MTP (suffix drafts only) | 1,669 | 64.5 | 1.22 s |
| Strata, MTP `--spec 3` | 1,572 | 92.7 | 1.30 s |
| Ollama `qwen4` MLX (12-07 tier1) | 1,949 | 66.5 | 1.04 s |
| llama.cpp UD-Q4_K_XL (12-07 tier1, 64K) | 987 | 54.6 | 2.06 s |

MTP drafts accepted on the bench: 288 of 424 (68%).

## Night run

scripts/night-strata.sh, started ~00:15 under caffeinate. Not started with start-night.sh (it commits and pushes). Order: Strata MTP 8x3, llama.cpp 128K 8x3, Strata no MTP 8x1.

## During the night (live notes)

- Strata MTP r1: t1 1.9 min PASS, t2 3.3 PASS, t3 1.2 PASS, t4 3.6 PASS, t5 2.7 PASS, t6 2.1 FAIL (reports_match_finance, convert_fixed_at_source: fix put in the wrong place, visible tests pass), t7 6.8 PASS (128K), t8 30.0 timeout FAIL (suite, output_identical_on_20k_orders; 115 steps, context ~72K, engine decoding ~100 tok/s, prompts reused from cache: not stuck, just not done).
- r2 t1 2.5 min PASS.
- Engine prompt cache works across Claude Code steps ("68265 reused + 45 read"), so each step reads only the new tokens.
- r2: t1 2.5 PASS, t2 1.8 PASS, t3 1.4 PASS, t4 7.4 FAIL (is_package), t5 1.0 PASS, t6 6.2 PASS, t7 8.6 PASS, t8 13.5 PASS. 7/8.
- r3: t1 1.0, t2 1.3, t3 1.2, t4 8.2, t5 2.6, t6 3.1, t7 5.0, t8 9.8, all PASS. 8/8. Strata MTP total 21/24.
- llama.cpp 128K r1: t1 4.2, t2 4.3, t3 1.5, t4 6.3, t5 1.5, t6 3.9, t7 9.7, t8 12.7, all PASS. 8/8. Speed: 964 prompt / 53.9 decode tok/s.
- llama.cpp 128K r2: t1 1.8, t2 2.3, t3 3.1, t4 11.4, t5 3.2, t6 16.8, t7 12.7, t8 19.4, all PASS. 8/8.
- llama.cpp 128K r3: t1 1.4, t2 4.0, t3 1.5, t4 12.1 FAIL (is_package, same miss as Strata t4 r2), t5 2.3, t6 3.4, t7 9.8, t8 17.1. 7/8. llama.cpp total 23/24.
- Strata no MTP r1: t1 2.6, t2 5.6, t3 1.4, t4 7.6, t5 1.4, t6 2.3, t7 3.3, t8 13.5, all PASS. 8/8.
- Night run done 05:48. All servers stopped.

## Summary (median minutes per job, passes)

| Job | Ollama qwen4 MLX (12-07) | Strata MTP | llama.cpp 128K | Strata no MTP (1 run) |
| --- | --- | --- | --- | --- |
| t1-symptom | 2.7 (3/3) | 1.9 (3/3) | 1.8 (3/3) | 2.6 (1/1) |
| t2-since | 2.0 (3/3) | 1.8 (3/3) | 4.0 (3/3) | 5.6 (1/1) |
| t3-ci | 1.4 (3/3) | 1.2 (3/3) | 1.5 (3/3) | 1.4 (1/1) |
| t4-refactor | 6.9 (3/3) | 7.4 (2/3) | 11.4 (2/3) | 7.6 (1/1) |
| t5-tests | 3.5 (3/3) | 2.6 (3/3) | 2.3 (3/3) | 1.4 (1/1) |
| t6-rounding | 5.3 (3/3) | 3.1 (2/3) | 3.9 (3/3) | 2.3 (1/1) |
| t7-format | 10.3 (3/3) | 6.7 (3/3) | 9.8 (3/3) | 3.3 (1/1) |
| t8-speed | 17.6 (3/3) | 13.4 (2/3) | 17.1 (3/3) | 13.5 (1/1) |
| Total | 24/24, 157 min | 21/24, 126 min | 23/24, 166 min | 8/8, 38 min |

Speed test (2K prompt): Ollama MLX 1,949 / 66.5; Strata MTP 1,594 / 91.7; Strata no MTP 1,676 / 65.1; llama.cpp 964 / 53.9 (prompt / decode tok/s).

Caveats: Ollama runs are from 12-07 at its 64K setting (MLX grows context as needed); Strata and llama.cpp ran 12-10 at 128K. Job times swing a lot run to run (t6 llama.cpp 3.4 to 16.8), so 3 runs give a rough median. Strata no MTP is one run. Strata runs with thinking on, effort high (its default).

Failures: Strata t6 r1 (fix in the wrong place), t8 r1 (30-min timeout, still working), t4 r2 (is_package); llama.cpp t4 r3 (is_package). The t4 miss happened on both engines with the same file, so it is the file or the model, not the engine. Ollama's MLX tag (a different 4-bit file, NVFP4) passed all 24.

Four diff.patch files over 50MB (generated report files from t8) are stored gzipped as diff.patch.gz to stay under GitHub limits.
