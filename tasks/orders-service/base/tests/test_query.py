import unittest
from decimal import Decimal

from orders.query import filter_orders, page_count, paginate, sort_orders

from .helpers import store


class QueryTests(unittest.TestCase):
    def setUp(self):
        self.store = store()
        self.orders = self.store.all_orders()
        self.customers = self.store.customers()

    def test_filter_status(self):
        result = filter_orders(self.orders, self.customers, status="cancelled")
        self.assertTrue(result)
        self.assertTrue(all(o.status == "cancelled" for o in result))

    def test_filter_country(self):
        result = filter_orders(self.orders, self.customers, country="IN")
        self.assertTrue(all(self.customers[o.customer_id].country == "IN" for o in result))

    def test_filter_customer_and_status(self):
        result = filter_orders(self.orders, self.customers, customer_id="C005", status="shipped")
        self.assertIn("ORD-1047", [o.id for o in result])

    def test_min_total(self):
        result = filter_orders(self.orders, self.customers, min_total=Decimal("10000"))
        self.assertTrue(all(o.currency in ("INR", "JPY") for o in result))

    def test_sort_desc_by_items(self):
        result = sort_orders(self.orders, self.customers, "items", reverse=True)
        self.assertGreaterEqual(result[0].item_count, result[-1].item_count)

    def test_bad_sort_key(self):
        with self.assertRaises(ValueError):
            sort_orders(self.orders, self.customers, "colour")

    def test_paginate(self):
        items = list(range(1, 24))
        self.assertEqual(paginate(items, 1, 10), list(range(1, 11)))
        self.assertEqual(paginate(items, 3, 10), [21, 22, 23])
        self.assertEqual(paginate(items, 4, 10), [])

    def test_page_count(self):
        self.assertEqual(page_count(23, 10), 3)
        self.assertEqual(page_count(0, 10), 1)
