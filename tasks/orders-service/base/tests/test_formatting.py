import json
import unittest
from datetime import datetime, timezone

from orders.formatting import order_detail, order_row, render, render_csv, render_table

from .helpers import customer, order


class FormattingTests(unittest.TestCase):
    def setUp(self):
        self.customer = customer()
        self.order = order(when=datetime(2026, 2, 10, 15, 0, tzinfo=timezone.utc))

    def test_row(self):
        row = order_row(self.order, self.customer)
        self.assertEqual(row["date"], "2026-02-10")
        self.assertEqual(row["items"], "2")
        self.assertEqual(row["total"], "$45.00")

    def test_table_has_header_and_rule(self):
        out = render_table([order_row(self.order, self.customer)])
        lines = out.splitlines()
        self.assertTrue(lines[0].startswith("id"))
        self.assertTrue(set(lines[1].replace(" ", "")) == {"-"})

    def test_empty_table(self):
        self.assertEqual(render_table([]), "no orders")

    def test_csv(self):
        out = render_csv([order_row(self.order, self.customer)])
        self.assertTrue(out.startswith("id,date,customer"))

    def test_json(self):
        rows = json.loads(render([order_row(self.order, self.customer)], "json"))
        self.assertEqual(rows[0]["id"], "T-1")

    def test_unknown_format(self):
        with self.assertRaises(ValueError):
            render([], "xml")

    def test_detail_lists_items_and_total(self):
        out = order_detail(self.order, self.customer)
        self.assertIn("2 x Thing (SKU-A)", out)
        self.assertIn("Total: $45.00", out)
