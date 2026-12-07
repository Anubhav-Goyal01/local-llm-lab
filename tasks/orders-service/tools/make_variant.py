"""Copy base/ into DEST and apply the changes for one task.

usage: python3 tools/make_variant.py TASK DEST
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# (file, old, new): old must appear exactly once
CHANGES = {
    "t1-symptom": [
        ("orders/timeutil.py",
         "    return to_local(dt, tz_name).date()",
         "    return dt.astimezone(UTC).replace(tzinfo=ZoneInfo(tz_name)).date()"),
    ],
    "t2-since": [],
    "t3-ci": [
        ("orders/currency.py", "def format_money(", "def format_amount("),
        ("orders/query.py", "    start = (page - 1) * per_page", "    start = page * per_page"),
        ("orders/storage.py", 'quantity=int(raw["quantity"])', 'quantity=int(raw["qty"])'),
    ],
    "t4-refactor": [],
    "t5-tests": [],
}


def main(task: str, dest: str) -> None:
    dest_path = Path(dest)
    shutil.copytree(ROOT / "base", dest_path, ignore=shutil.ignore_patterns("__pycache__"))
    for rel, old, new in CHANGES[task]:
        f = dest_path / rel
        text = f.read_text()
        if text.count(old) != 1:
            sys.exit(f"{task}: {rel}: expected one match for {old!r}")
        f.write_text(text.replace(old, new))
    git = lambda *a: subprocess.run(["git", *a], cwd=dest_path, check=True, capture_output=True)
    git("init", "-q", "-b", "main")
    git("add", "-A")
    git("-c", "user.name=dev", "-c", "user.email=dev@example.com", "commit", "-qm", "orders service")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
