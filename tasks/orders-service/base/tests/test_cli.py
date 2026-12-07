import contextlib
import io
import json
import unittest

from orders.cli import main


def run(*argv) -> tuple[int, str]:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = main(list(argv))
    return code, out.getvalue()


class CliTests(unittest.TestCase):
    def test_list_json(self):
        code, out = run("list", "--format", "json", "--per-page", "100")
        self.assertEqual(code, 0)
        self.assertEqual(len(json.loads(out)), 74)

    def test_list_filters(self):
        code, out = run("list", "--status", "cancelled", "--format", "json", "--per-page", "100")
        rows = json.loads(out)
        self.assertTrue(rows)
        self.assertTrue(all(r["status"] == "cancelled" for r in rows))

    def test_list_pages(self):
        _, first = run("list", "--format", "json", "--per-page", "10")
        _, second = run("list", "--format", "json", "--per-page", "10", "--page", "2")
        ids1 = [r["id"] for r in json.loads(first)]
        ids2 = [r["id"] for r in json.loads(second)]
        self.assertEqual(len(ids1), 10)
        self.assertFalse(set(ids1) & set(ids2))

    def test_table_footer(self):
        _, out = run("list")
        self.assertIn("page 1 of 4, 74 orders", out)

    def test_show(self):
        code, out = run("show", "ORD-1002")
        self.assertEqual(code, 0)
        self.assertIn("Order ORD-1002", out)

    def test_show_missing(self):
        with contextlib.redirect_stderr(io.StringIO()):
            code, _ = run("show", "ORD-0000")
        self.assertEqual(code, 1)

    def test_report_json(self):
        _, out = run("report", "--format", "json", "--now", "2026-04-30T00:00:00Z")
        self.assertEqual(json.loads(out)["currency"], "USD")
