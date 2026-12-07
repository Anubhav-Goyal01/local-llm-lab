# local-llm-lab

Setups, test tasks and results for running LLMs locally, mostly on Macs.

Every number written up elsewhere comes from a run in `runs/`, with its logs.

## Layout

```
machines/   hardware and software versions each run was done on
setups/     how each app or server is installed and started
models/     per model: which copies exist, which apps load them, settings
tasks/      coding tasks with a pass/fail check, used for Claude Code runs
scripts/    run a task, measure speed, watch memory, build result tables
runs/       one folder per test: plan, raw logs, results
```

## Machines

- [M5 Pro, 48GB](machines/m5-pro-48gb.md)

## Runs

- [2026-12-07: Qwen4-35B-A3B vs Qwen3.8-27B](runs/2026-12-07-qwen4-vs-qwen38-27b/plan.md)
