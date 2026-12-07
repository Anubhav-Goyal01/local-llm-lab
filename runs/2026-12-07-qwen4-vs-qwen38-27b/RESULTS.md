# Results

## Claude Code tasks

Pass count per task across runs; time is the median wall time in minutes.

| Setup | t1 | t2 | t3 | t4 | t5 | t6 | t7 | t8 | Total | Median min | Peak GB | Max swap GB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ollama-default | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 | 1/1 | 13/13 | 2.9 | 47.5 | 3.4 |

## Every run

| Setup | Task | Run | Pass | Failed checks | Min | First reply s | Turns | Blocked | Errors |
|---|---|---|---|---|---|---|---|---|---|
| ollama-default | t1-symptom | r1 | yes |  | 2.9 | 42 | 30 | 7 | 2 |
| ollama-default | t1-symptom | r2 | yes |  | 2.7 | 11 | 44 | 6 | 4 |
| ollama-default | t2-since | r1 | yes |  | 2.0 | 8 | 27 | 0 | 0 |
| ollama-default | t2-since | r2 | yes |  | 1.7 | 5 | 26 | 1 | 0 |
| ollama-default | t3-ci | r1 | yes |  | 1.1 | 5 | 32 | 1 | 2 |
| ollama-default | t3-ci | r2 | yes |  | 1.4 | 4 | 30 | 2 | 1 |
| ollama-default | t4-refactor | r1 | yes |  | 6.9 | 9 | 49 | 4 | 5 |
| ollama-default | t4-refactor | r2 | yes |  | 4.8 | 5 | 47 | 5 | 3 |
| ollama-default | t5-tests | r1 | yes |  | 3.5 | 9 | 22 | 5 | 3 |
| ollama-default | t5-tests | r2 | yes |  | 1.4 | 7 | 14 | 0 | 0 |
| ollama-default | t6-rounding | r1 | yes |  | 8.7 | 11 | 35 | 5 | 1 |
| ollama-default | t7-format | r1 | yes |  | 5.6 | 10 | 58 | 4 | 4 |
| ollama-default | t8-speed | r1 | yes |  | 17.6 | 9 | 61 | 7 | 4 |
