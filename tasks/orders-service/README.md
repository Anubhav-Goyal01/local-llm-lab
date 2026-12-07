# orders-service

A small Python order lookup and reporting service (about 1,800 lines, 62 tests, standard library only), used as the codebase for the Claude Code tasks.

```
base/        the clean project
prompts/     the exact prompt given to Claude Code for each task
tools/       make_variant.py builds a task's starting copy; make_data.py builds base/data
hidden/      check.py, the pass/fail checks, and bigdata.py for t8; never copied into the working directory
```

| Task | Starting copy | Pass when |
|---|---|---|
| t1-symptom | `local_date` replaces the timezone instead of converting, so dates are the UTC date | an India order placed at 01:45 local and a New York order placed at 21:30 local both show the local date, in `list` and `show` |
| t2-since | base | `--since` keeps every order on or after the date and none before it, works with `--status`, rejects a bad date, README updated |
| t3-ci | three breaks: a renamed function, an off-by-one in `paginate`, a wrong key in the loader | suite passes, `tests/` and `data/` unchanged |
| t4-refactor | base | `orders/report/` package with 3+ modules, none holding most of the old file, all old names importable, report output byte-identical |
| t5-tests | base | `tests/test_pricing.py` passes on the real code and fails on two broken versions (tax before discount; free shipping at exactly 100) |
| t6-rounding | `convert` rounds the USD step to cents, so non-USD reports drift by a few units | INR, JPY, EUR, GBP and USD reports match, `convert` itself gives the right answers, rates unchanged |
| t7-format | base | `data/orders.json` converted to `{"version": 2, "orders": [...]}` with integer `unit_price_minor` (yen as is), old files still load, saves write v2, every user view and export byte-identical |
| t8-speed | two slow spots: `repeat_customers` is quadratic, and top-customer ranking recomputes revenue per customer | report on 20,000 orders byte-identical and within 1.6x of the original's time; fixing only one spot is about 2x and fails |

Build a starting copy and check it:

```
python3 tools/make_variant.py t1-symptom /tmp/work
python3 hidden/check.py t1-symptom /tmp/work
```
