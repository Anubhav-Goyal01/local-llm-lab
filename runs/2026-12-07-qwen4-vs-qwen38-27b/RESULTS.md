# Results

## Claude Code tasks

Pass count per task across runs; time is the median wall time in minutes.

| Setup | t1 | t2 | t3 | t4 | t5 | t6 | t7 | t8 | Total | Median min | Peak GB | Max swap GB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llama-qwen4-UD-Q4_K_XL | 1/1 | 1/1 | 1/1 | 0/1 | 1/1 | 1/1 | 1/1 | 1/1 | 7/8 | 5.1 | 46.5 | 5.6 |
| ollama-default | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 24/24 | 3.9 | 47.7 | 6.1 |
| ollama-default-27b | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 24/24 | 7.6 | 47.0 | 5.9 |
| ollama-q4km | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 8/8 | 5.8 | 45.8 | 4.5 |
| omlx-qwen4 | 1/1 | 1/1 | 1/1 | 0/1 | 1/1 | 1/1 | 0/1 | 0/1 | 5/8 | 6.2 | 45.9 | 5.5 |

## Every run

| Setup | Task | Run | Pass | Failed checks | Min | First reply s | Turns | Blocked | Errors |
|---|---|---|---|---|---|---|---|---|---|
| llama-qwen4-UD-Q4_K_XL | t1-symptom | r1 | yes |  | 3.8 | 18 | 41 | 4 | 2 |
| llama-qwen4-UD-Q4_K_XL | t2-since | r1 | yes |  | 3.2 | 17 | 42 | 4 | 1 |
| llama-qwen4-UD-Q4_K_XL | t3-ci | r1 | yes |  | 2.5 | 18 | 40 | 1 | 5 |
| llama-qwen4-UD-Q4_K_XL | t4-refactor | r1 | no | is_package | 6.1 | 18 | 39 | 4 | 6 |
| llama-qwen4-UD-Q4_K_XL | t5-tests | r1 | yes |  | 2.2 | 17 | 13 | 0 | 0 |
| llama-qwen4-UD-Q4_K_XL | t6-rounding | r1 | yes |  | 5.1 | 17 | 27 | 2 | 0 |
| llama-qwen4-UD-Q4_K_XL | t7-format | r1 | yes |  | 10.6 | 17 | 61 | 5 | 6 |
| llama-qwen4-UD-Q4_K_XL | t8-speed | r1 | yes |  | 19.3 | 17 | 61 | 9 | 7 |
| ollama-default | t1-symptom | r1 | yes |  | 2.9 | 42 | 30 | 7 | 2 |
| ollama-default | t1-symptom | r2 | yes |  | 2.7 | 11 | 44 | 6 | 4 |
| ollama-default | t1-symptom | r3 | yes |  | 1.1 | 11 | 15 | 3 | 0 |
| ollama-default | t2-since | r1 | yes |  | 2.0 | 8 | 27 | 0 | 0 |
| ollama-default | t2-since | r2 | yes |  | 1.7 | 5 | 26 | 1 | 0 |
| ollama-default | t2-since | r3 | yes |  | 2.1 | 5 | 29 | 2 | 0 |
| ollama-default | t3-ci | r1 | yes |  | 1.1 | 5 | 32 | 1 | 2 |
| ollama-default | t3-ci | r2 | yes |  | 1.4 | 4 | 30 | 2 | 1 |
| ollama-default | t3-ci | r3 | yes |  | 2.8 | 4 | 51 | 3 | 1 |
| ollama-default | t4-refactor | r1 | yes |  | 6.9 | 9 | 49 | 4 | 5 |
| ollama-default | t4-refactor | r2 | yes |  | 4.8 | 5 | 47 | 5 | 3 |
| ollama-default | t4-refactor | r3 | yes |  | 9.9 | 5 | 51 | 6 | 11 |
| ollama-default | t5-tests | r1 | yes |  | 3.5 | 9 | 22 | 5 | 3 |
| ollama-default | t5-tests | r2 | yes |  | 1.4 | 7 | 14 | 0 | 0 |
| ollama-default | t5-tests | r3 | yes |  | 3.9 | 5 | 21 | 0 | 3 |
| ollama-default | t6-rounding | r1 | yes |  | 8.7 | 11 | 35 | 5 | 1 |
| ollama-default | t6-rounding | r2 | yes |  | 5.3 | 4 | 31 | 4 | 1 |
| ollama-default | t6-rounding | r3 | yes |  | 2.6 | 4 | 18 | 0 | 0 |
| ollama-default | t7-format | r1 | yes |  | 5.6 | 10 | 58 | 4 | 4 |
| ollama-default | t7-format | r2 | yes |  | 10.3 | 31 | 76 | 2 | 2 |
| ollama-default | t7-format | r3 | yes |  | 16.0 | 6 | 61 | 6 | 4 |
| ollama-default | t8-speed | r1 | yes |  | 17.6 | 9 | 61 | 7 | 4 |
| ollama-default | t8-speed | r2 | yes |  | 25.4 | 9 | 18 | 7 | 4 |
| ollama-default | t8-speed | r3 | yes |  | 16.6 | 8 | 61 | 7 | 6 |
| ollama-default-27b | t1-symptom | r1 | yes |  | 5.8 | 45 | 28 | 3 | 2 |
| ollama-default-27b | t1-symptom | r2 | yes |  | 3.9 | 40 | 19 | 2 | 0 |
| ollama-default-27b | t1-symptom | r3 | yes |  | 3.6 | 15 | 24 | 2 | 4 |
| ollama-default-27b | t2-since | r1 | yes |  | 6.9 | 16 | 39 | 6 | 1 |
| ollama-default-27b | t2-since | r2 | yes |  | 6.8 | 43 | 33 | 4 | 0 |
| ollama-default-27b | t2-since | r3 | yes |  | 7.6 | 39 | 34 | 3 | 1 |
| ollama-default-27b | t3-ci | r1 | yes |  | 3.6 | 13 | 30 | 1 | 0 |
| ollama-default-27b | t3-ci | r2 | yes |  | 3.6 | 16 | 26 | 0 | 0 |
| ollama-default-27b | t3-ci | r3 | yes |  | 3.7 | 38 | 20 | 0 | 0 |
| ollama-default-27b | t4-refactor | r1 | yes |  | 29.4 | 14 | 55 | 8 | 4 |
| ollama-default-27b | t4-refactor | r2 | yes |  | 16.6 | 14 | 46 | 7 | 4 |
| ollama-default-27b | t4-refactor | r3 | yes* |  | 30.0 | 39 | limit | 5 | 6 |
| ollama-default-27b | t5-tests | r1 | yes |  | 3.6 | 13 | 13 | 2 | 1 |
| ollama-default-27b | t5-tests | r2 | yes |  | 6.8 | 13 | 16 | 6 | 0 |
| ollama-default-27b | t5-tests | r3 | yes |  | 9.6 | 39 | 28 | 4 | 8 |
| ollama-default-27b | t6-rounding | r1 | yes |  | 5.8 | 16 | 27 | 4 | 2 |
| ollama-default-27b | t6-rounding | r2 | yes |  | 14.2 | 14 | 36 | 5 | 6 |
| ollama-default-27b | t6-rounding | r3 | yes |  | 7.1 | 38 | 24 | 1 | 0 |
| ollama-default-27b | t7-format | r1 | yes |  | 17.0 | 13 | 54 | 6 | 0 |
| ollama-default-27b | t7-format | r2 | yes |  | 19.3 | 13 | 48 | 4 | 4 |
| ollama-default-27b | t7-format | r3 | yes |  | 25.6 | 38 | 60 | 5 | 5 |
| ollama-default-27b | t8-speed | r1 | yes |  | 21.4 | 16 | 64 | 8 | 6 |
| ollama-default-27b | t8-speed | r2 | yes |  | 14.3 | 13 | 55 | 11 | 7 |
| ollama-default-27b | t8-speed | r3 | yes |  | 21.4 | 39 | 65 | 9 | 6 |
| ollama-q4km | t1-symptom | r1 | yes |  | 5.0 | 21 | 30 | 1 | 2 |
| ollama-q4km | t2-since | r1 | yes |  | 6.2 | 22 | 40 | 5 | 1 |
| ollama-q4km | t3-ci | r1 | yes |  | 1.7 | 18 | 24 | 1 | 0 |
| ollama-q4km | t4-refactor | r1 | yes |  | 5.2 | 17 | 43 | 7 | 2 |
| ollama-q4km | t5-tests | r1 | yes |  | 4.4 | 17 | 25 | 1 | 1 |
| ollama-q4km | t6-rounding | r1 | yes |  | 5.8 | 18 | 25 | 2 | 0 |
| ollama-q4km | t7-format | r1 | yes |  | 13.5 | 18 | 59 | 8 | 2 |
| ollama-q4km | t8-speed | r1 | yes |  | 17.1 | 18 | 43 | 4 | 1 |
| omlx-qwen4 | t1-symptom | r1 | yes |  | 4.2 | 16 | 47 | 3 | 1 |
| omlx-qwen4 | t2-since | r1 | yes |  | 25.0 | 3 | 46 | 1 | 1 |
| omlx-qwen4 | t3-ci | r1 | yes |  | 6.2 | 8 | 54 | 1 | 1 |
| omlx-qwen4 | t4-refactor | r1 | no | is_package, split_into_modules, actually_split | 22.1 | 3 | 25 | 2 | 0 |
| omlx-qwen4 | t5-tests | r1 | yes |  | 1.8 | 3 | 14 | 0 | 1 |
| omlx-qwen4 | t6-rounding | r1 | yes |  | 13.8 | 3 | 43 | 4 | 0 |
| omlx-qwen4 | t7-format | r1 | no | data_file_is_v2, data_values_exact, saves_v2_round_trip | 3.2 | 3 | 24 | 0 | 1 |
| omlx-qwen4 | t8-speed | r1 | no | fast_enough | 0.0 | 1 | 1 | 0 | 0 |

## Speed

| Setup | Loads | First token s | Prefill tok/s | Decode tok/s | Peak GB | Note |
|---|---|---|---|---|---|---|
| llama-27b-UD-Q4_K_XL | yes | 7.87 | 262.2 | 13.6 | 38.0 |  |
| llama-qwen4-UD-IQ4_XS | yes | 2.0 | 1016.7 | 59.6 | 34.2 |  |
| llama-qwen4-UD-Q4_K_XL | yes | 2.06 | 987.4 | 54.6 | 38.8 |  |
| llama-qwen4-UD-Q6_K | yes | 2.14 | 951.0 | 53.0 | 42.7 |  |
| llama-qwen4-bartowski-IQ4_XS | yes | 1.99 | 1020.3 | 55.1 | 35.0 |  |
| mlxvlm-qwen4-mlx-4bit | no |  |  |  | 28.2 | HTTPError: HTTP Error 400: Bad Request |
| ollama-qwen3-8-27b | yes | 5.58 | 362.3 | 33.8 | 38.7 |  |
| ollama-qwen4-35b-a3b-q4_K_M | yes | 2.14 | 949.7 | 57.0 | 40.6 |  |
| ollama-qwen4 | yes | 1.04 | 1948.6 | 66.5 | 41.6 |  |
| omlx-qwen38-27b-mlx-4bit | yes | 5.35 | 386.1 | 17.3 | 41.9 |  |
| omlx-qwen4-mlx-4bit | yes | 0.91 | 2226.4 | 97.8 | 43.5 |  |

## Settings

| Setup | Loads | First token s | Prefill tok/s | Decode tok/s | Peak GB | Note |
|---|---|---|---|---|---|---|
| ctx-128k | yes | 2.07 | 981.9 | 54.5 | 41.2 |  |
| ctx-32k | yes | 2.05 | 990.0 | 54.4 | 39.4 |  |
| default | yes | 2.06 | 986.0 | 54.4 | 38.8 |  |
| kv-q8_0 | yes | 2.16 | 940.0 | 54.4 | 38.4 |  |
| mtp | yes | 2.27 | 894.9 | 57.3 | 41.7 |  |
| reasoning-high | yes | 2.07 | 980.8 | 54.6 | 39.5 |  |
| reasoning-low | yes | 2.07 | 983.6 | 54.5 | 39.5 |  |
| reasoning-off | yes | 2.06 | 986.7 | 54.2 | 39.3 |  |
