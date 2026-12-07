import json
import unittest
from datetime import datetime, timezone

from orders.report import (
    build_summary,
    cancellation_rate,
    monthly_totals,
    render_report,
    report,
    status_breakdown,
    top_customers,
    top_skus,
)

from .helpers import store

NOW = datetime(2026, 4, 30, tzinfo=timezone.utc)


class ReportTests(unittest.TestCase):
    def setUp(self):
        s = store()
        self.orders = s.all_orders()
        self.customers = s.customers()

    def test_monthly_covers_jan_to_apr(self):
        months = [m.month for m in monthly_totals(self.orders, self.customers, "USD")]
        self.assertEqual(months, ["2026-01", "2026-02", "2026-03", "2026-04"])

    def test_status_shares_add_up(self):
        shares = sum(s.share for s in status_breakdown(self.orders))
        self.assertAlmostEqual(float(shares), 100.0, delta=0.5)

    def test_top_customers_sorted(self):
        top = top_customers(self.orders, self.customers, "USD")
        self.assertEqual(len(top), 5)
        self.assertEqual([c.revenue for c in top], sorted((c.revenue for c in top), reverse=True))

    def test_top_skus(self):
        self.assertEqual(top_skus(self.orders, "USD")[0].sku, "SKU-JKT-06")

    def test_cancellation_rate_is_percent(self):
        rate = cancellation_rate(self.orders)
        self.assertTrue(0 <= rate <= 100)

    def test_text_sections(self):
        out = report(self.orders, self.customers, "text", now=NOW)
        for heading in ("By month", "Top customers", "Top products", "Status", "By country", "Shipping"):
            self.assertIn(heading, out)

    def test_markdown(self):
        out = report(self.orders, self.customers, "md", now=NOW)
        self.assertTrue(out.startswith("# Orders report (USD)"))
        self.assertIn("## By country", out)

    def test_json(self):
        data = json.loads(report(self.orders, self.customers, "json", now=NOW))
        self.assertEqual(data["order_count"], 74)
        self.assertEqual(data["generated_at"], "2026-04-30T00:00:00Z")

    def test_other_currency(self):
        summary = build_summary(self.orders, self.customers, "INR", NOW)
        self.assertIn("₹", render_report(summary, "text"))

    def test_unknown_format(self):
        with self.assertRaises(ValueError):
            render_report(build_summary(self.orders, self.customers, now=NOW), "pdf")
