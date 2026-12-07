import shutil
import tempfile
import unittest
from pathlib import Path

from orders.storage import DEFAULT_DATA_DIR, NotFound, OrderStore

from .helpers import store


class StorageTests(unittest.TestCase):
    def test_loads_sample_data(self):
        s = store()
        self.assertEqual(len(s.all_orders()), 74)
        self.assertEqual(len(s.customers()), 12)

    def test_orders_sorted_by_time(self):
        orders = store().all_orders()
        self.assertEqual(orders, sorted(orders, key=lambda o: o.created_at))

    def test_items_parsed(self):
        order = store().get_order("ORD-1001")
        self.assertEqual(order.item_count, 6)
        self.assertEqual(order.discount_code, "WELCOME10")

    def test_missing(self):
        with self.assertRaises(NotFound):
            store().get_order("ORD-9999")

    def test_save_round_trip(self):
        s = store()
        with tempfile.TemporaryDirectory() as d:
            s.save(d)
            shutil.copy(DEFAULT_DATA_DIR / "customers.json", Path(d) / "customers.json")
            again = OrderStore.load(d)
        self.assertEqual([o.id for o in again.all_orders()], [o.id for o in s.all_orders()])
