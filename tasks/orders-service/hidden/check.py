"""Hidden checks. Never copied into the model's working directory.

usage: python3 hidden/check.py TASK WORKDIR   -> prints one JSON line
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "base"
NOW = "2026-04-30T00:00:00Z"


def sh(args, cwd, timeout=120):
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr


def suite(cwd, module=None):
    args = [sys.executable, "-m", "unittest", "-q"] + ([module] if module else [])
    code, out, err = sh(args, cwd)
    return code == 0, err[-2000:]


def cli(cwd, *argv):
    return sh([sys.executable, "-m", "orders", *argv], cwd)


def digest(paths):
    h = hashlib.sha256()
    for p in sorted(paths):
        h.update(p.name.encode())
        h.update(p.read_bytes())
    return h.hexdigest()


def rows(cwd, *extra):
    code, out, _ = cli(cwd, "list", "--format", "json", "--per-page", "500", *extra)
    return json.loads(out) if code == 0 else None


# ---------------------------------------------------------------- tasks

def t1(work):
    c = {}
    c["suite"], _ = suite(work)
    r = {x["id"]: x["date"] for x in (rows(work) or [])}
    c["india_evening_order"] = r.get("ORD-1046") == "2026-03-11"
    c["us_late_order"] = r.get("ORD-1047") == "2026-03-11"
    code, out, _ = cli(work, "show", "ORD-1046")
    c["show_uses_local_date"] = "Placed: 2026-03-11" in out
    return c


def _dates(order, customers):
    from zoneinfo import ZoneInfo
    from datetime import datetime
    ts = datetime.fromisoformat(order["created_at"].replace("Z", "+00:00"))
    tz = customers[order["customer_id"]]["timezone"]
    return ts.date(), ts.astimezone(ZoneInfo(tz)).date()


def t2(work):
    c = {}
    c["suite"], _ = suite(work)
    orders = json.loads((BASE / "data/orders.json").read_text())
    customers = {x["id"]: x for x in json.loads((BASE / "data/customers.json").read_text())}
    since = date(2026, 3, 1)
    must_in = {o["id"] for o in orders if min(_dates(o, customers)) >= since}
    must_out = {o["id"] for o in orders if max(_dates(o, customers)) < since}
    got = rows(work, "--since", "2026-03-01")
    ids = {x["id"] for x in got} if got is not None else set()
    c["since_includes"] = got is not None and must_in <= ids
    c["since_excludes"] = got is not None and not (must_out & ids)
    got2 = rows(work, "--since", "2026-03-01", "--status", "delivered")
    c["since_with_status"] = got2 is not None and all(x["status"] == "delivered" for x in got2) and bool(got2)
    code, _, _ = cli(work, "list", "--since", "yesterday")
    c["rejects_bad_date"] = code != 0
    c["readme_mentions_since"] = "--since" in (Path(work) / "README.md").read_text()
    return c


def t3(work):
    c = {}
    c["suite"], _ = suite(work)
    work = Path(work).resolve()
    c["tests_unchanged"] = digest((work / "tests").glob("*.py")) == digest((BASE / "tests").glob("*.py"))
    c["data_unchanged"] = digest((work / "data").glob("*.json")) == digest((BASE / "data").glob("*.json"))
    return c


REPORT_NAMES = [
    "Summary", "MonthlyTotal", "CustomerTotal", "SkuTotal", "StatusCount", "CountryTotal",
    "DiscountUsage", "OpenOrderAge", "monthly_totals", "top_customers", "top_skus",
    "status_breakdown", "country_breakdown", "discount_usage", "shipping_mix",
    "oldest_open_orders", "cancellation_rate", "repeat_customer_rate", "total_revenue",
    "average_order_value", "build_summary", "render_text", "render_markdown", "render_json",
    "summary_to_dict", "render_report", "report", "REPORT_FORMATS", "REVENUE_STATUSES",
]


def t4(work):
    c = {}
    c["suite"], _ = suite(work)
    pkg = Path(work) / "orders" / "report"
    c["is_package"] = (pkg / "__init__.py").exists() and not (Path(work) / "orders" / "report.py").exists()
    modules = [p for p in pkg.glob("*.py") if p.name != "__init__.py"]
    c["split_into_modules"] = len(modules) >= 3
    # no module may keep most of the old file: largest under 60% of the original 531 lines
    c["actually_split"] = bool(modules) and max(len(p.read_text().splitlines()) for p in modules) < 319
    probe = "import orders.report as r; missing=[n for n in %r if not hasattr(r, n)]; print(','.join(missing))" % REPORT_NAMES
    code, out, _ = sh([sys.executable, "-c", probe], work)
    c["old_imports_work"] = code == 0 and out.strip() == ""
    same = True
    for fmt in ("text", "md", "json"):
        _, before, _ = cli(BASE, "report", "--format", fmt, "--now", NOW)
        _, after, _ = cli(work, "report", "--format", fmt, "--now", NOW)
        same = same and before == after and bool(before)
    c["output_identical"] = same
    return c


MUTANTS = {
    "tax_before_discount": ("    tax = compute_tax(taxable, customer.country)",
                            "    tax = compute_tax(subtotal, customer.country)"),
    "free_shipping_boundary": ("discounted_subtotal >= FREE_SHIPPING_THRESHOLD",
                               "discounted_subtotal > FREE_SHIPPING_THRESHOLD"),
}


def t5(work):
    c = {}
    test_file = Path(work) / "tests" / "test_pricing.py"
    c["test_file_exists"] = test_file.exists()
    if not test_file.exists():
        return c
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp) / "w"
        shutil.copytree(BASE, d, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(test_file, d / "tests" / "test_pricing.py")
        for extra in (Path(work) / "tests").glob("*.py"):
            if not (d / "tests" / extra.name).exists():
                shutil.copy(extra, d / "tests" / extra.name)
        c["passes_on_correct_code"], _ = suite(d, "tests.test_pricing")
        original = (d / "orders" / "pricing.py").read_text()
        for name, (old, new) in MUTANTS.items():
            assert original.count(old) == 1, name
            (d / "orders" / "pricing.py").write_text(original.replace(old, new))
            ok, _ = suite(d, "tests.test_pricing")
            c[f"catches_{name}"] = not ok
        (d / "orders" / "pricing.py").write_text(original)
    return c


# ---------------------------------------------------------------- harder tasks

def _cli_env(cwd, data_dir, *argv):
    import os
    env = {**os.environ, "ORDERS_DATA_DIR": str(data_dir)}
    p = subprocess.run([sys.executable, "-m", "orders", *argv], cwd=cwd, env=env,
                       capture_output=True, text=True, timeout=300)
    return p.returncode, p.stdout


CONVERT_PROBE = """
from decimal import Decimal
from orders.currency import convert
codes = ["USD", "INR", "GBP", "EUR", "JPY"]
for a in ["0.01", "1", "3.33", "17.49", "999.99", "12345.67", "250000"]:
    for s in codes:
        for t in codes:
            print(a, s, t, convert(Decimal(a), s, t))
"""

RATES_PROBE = "from orders.currency import RATES_TO_USD as r; print(sorted((k, str(v)) for k, v in r.items()))"


def t6(work):
    c = {}
    c["suite"], _ = suite(work)
    same = True
    for cur in ("USD", "INR", "JPY", "EUR", "GBP"):
        for fmt in ("text", "json"):
            _, before, _ = cli(BASE, "report", "--format", fmt, "--currency", cur, "--now", NOW)
            _, after, _ = cli(work, "report", "--format", fmt, "--currency", cur, "--now", NOW)
            same = same and before == after and bool(before)
    c["reports_match_finance"] = same
    _, want, _ = sh([sys.executable, "-c", CONVERT_PROBE], BASE)
    _, got, _ = sh([sys.executable, "-c", CONVERT_PROBE], work)
    c["convert_fixed_at_source"] = bool(want) and want == got
    _, want, _ = sh([sys.executable, "-c", RATES_PROBE], BASE)
    _, got, _ = sh([sys.executable, "-c", RATES_PROBE], work)
    c["rates_unchanged"] = want == got
    return c


def _minor(price, currency):
    from decimal import Decimal
    places = 0 if currency == "JPY" else 2
    return int(Decimal(price).scaleb(places))


SAVE_PROBE = """
import json, sys, tempfile
from orders.storage import OrderStore
src = sys.argv[1]
s = OrderStore.load(src)
with tempfile.TemporaryDirectory() as d:
    s.save(d)
    raw = json.loads(open(d + "/orders.json").read())
    import shutil; shutil.copy(src + "/customers.json", d + "/customers.json")
    again = OrderStore.load(d)
    same = [(o.id, [(i.sku, i.quantity, str(i.unit_price)) for i in o.items]) for o in again.all_orders()] == \\
           [(o.id, [(i.sku, i.quantity, str(i.unit_price)) for i in o.items]) for o in s.all_orders()]
ok = isinstance(raw, dict) and raw.get("version") == 2 and all(
    isinstance(i.get("unit_price_minor"), int) and "unit_price" not in i for o in raw["orders"] for i in o["items"])
print("OK" if ok and same else "BAD")
"""

USER_VIEWS = [
    ("list", "--format", "json", "--per-page", "500"),
    ("list", "--per-page", "500"),
    ("show", "ORD-1001"), ("show", "ORD-1007"), ("show", "ORD-1023"),
    ("report", "--format", "text", "--currency", "INR", "--now", NOW),
    ("report", "--format", "json", "--now", NOW),
]


def t7(work):
    c = {}
    work = Path(work).resolve()
    c["suite"], _ = suite(work)
    base_orders = json.loads((BASE / "data/orders.json").read_text())
    try:
        raw = json.loads((work / "data/orders.json").read_text())
    except (OSError, json.JSONDecodeError):
        raw = None
    c["data_file_is_v2"] = isinstance(raw, dict) and raw.get("version") == 2 and isinstance(raw.get("orders"), list)
    ok = c["data_file_is_v2"] and len(raw["orders"]) == len(base_orders)
    if ok:
        for b, n in zip(base_orders, raw["orders"]):
            keys = ("id", "customer_id", "created_at", "status", "currency", "discount_code", "shipping_method", "notes")
            ok = ok and all(b.get(k) == n.get(k) for k in keys) and len(b["items"]) == len(n["items"])
            for bi, ni in zip(b["items"], n["items"]):
                ok = ok and "unit_price" not in ni and ni.get("unit_price_minor") == _minor(bi["unit_price"], b["currency"]) \
                     and type(ni.get("unit_price_minor")) is int \
                     and all(bi[k] == ni.get(k) for k in ("sku", "name", "quantity"))
    c["data_values_exact"] = bool(ok)
    same_new, same_old = True, True
    with tempfile.TemporaryDirectory() as tmp:
        old_dir = Path(tmp) / "old"
        shutil.copytree(BASE / "data", old_dir)
        for argv in USER_VIEWS:
            _, before = _cli_env(BASE, BASE / "data", *argv)
            _, after_new = _cli_env(work, work / "data", *argv)
            _, after_old = _cli_env(work, old_dir, *argv)
            same_new = same_new and bool(before) and before == after_new
            same_old = same_old and bool(before) and before == after_old
        for ext in ("json", "csv"):
            out_b, out_w = Path(tmp) / f"b.{ext}", Path(tmp) / f"w.{ext}"
            _cli_env(BASE, BASE / "data", "export", str(out_b))
            _cli_env(work, work / "data", "export", str(out_w))
            same_new = same_new and out_b.exists() and out_w.exists() and out_b.read_bytes() == out_w.read_bytes()
        c["views_unchanged"] = same_new
        c["reads_old_format"] = same_old
        _, out, _ = sh([sys.executable, "-c", SAVE_PROBE, str(old_dir)], work)
        c["saves_v2_round_trip"] = out.strip() == "OK"
    return c


def _time_report(cwd, data_dir, runs=3):
    import time
    times, out = [], None
    for _ in range(runs):
        t0 = time.perf_counter()
        _, out = _cli_env(cwd, data_dir, "report", "--format", "json", "--currency", "INR", "--now", NOW)
        times.append(time.perf_counter() - t0)
    return sorted(times)[len(times) // 2], out


def t8(work):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from bigdata import build
    c = {}
    c["suite"], _ = suite(work)
    with tempfile.TemporaryDirectory() as tmp:
        build(tmp, 20000, 2000)
        base_t, base_out = _time_report(BASE, tmp)
        work_t, work_out = _time_report(work, tmp)
        same = base_out == work_out and bool(base_out)
        for argv in (("report", "--format", "text", "--currency", "JPY", "--now", NOW),
                     ("report", "--format", "md", "--now", NOW)):
            _, a = _cli_env(BASE, tmp, *argv)
            _, b = _cli_env(work, tmp, *argv)
            same = same and a == b and bool(a)
    c["output_identical_on_20k_orders"] = same
    # base, with both slow spots absent, is the target; fixing only one leaves it about 2.5x slower
    c["fast_enough"] = work_t <= base_t * 1.6
    print(json.dumps({"base_s": round(base_t, 2), "work_s": round(work_t, 2)}), file=sys.stderr)
    return c


TASKS = {"t1-symptom": t1, "t2-since": t2, "t3-ci": t3, "t4-refactor": t4, "t5-tests": t5,
         "t6-rounding": t6, "t7-format": t7, "t8-speed": t8}


if __name__ == "__main__":
    task, work = sys.argv[1], sys.argv[2]
    checks = TASKS[task](work)
    print(json.dumps({"task": task, "pass": all(checks.values()), "checks": checks}))
