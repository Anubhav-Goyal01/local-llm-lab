import unittest
from datetime import date, datetime, timezone
from decimal import Decimal

from orders.events import InvalidTransition, can_transition, transition
from orders.inventory import Inventory, OutOfStock
from orders.models import LineItem
from orders.shipping import estimated_delivery, route
from orders.validation import validate_order

from .helpers import customer, order


class EventTests(unittest.TestCase):
    def test_allowed(self):
        self.assertTrue(can_transition("paid", "packed"))
        self.assertFalse(can_transition("delivered", "paid"))

    def test_transition_updates_status(self):
        o = order(status="paid")
        change = transition(o, "packed", datetime(2026, 2, 11, tzinfo=timezone.utc))
        self.assertEqual((change.old, change.new, o.status), ("paid", "packed", "packed"))

    def test_invalid(self):
        with self.assertRaises(InvalidTransition):
            transition(order(status="cancelled"), "paid", datetime(2026, 2, 11, tzinfo=timezone.utc))


class InventoryTests(unittest.TestCase):
    def test_reserve_and_commit(self):
        inv = Inventory({"SKU-A": 5})
        o = order()
        inv.reserve(o)
        self.assertEqual(inv.available("SKU-A"), 3)
        inv.commit(o)
        self.assertEqual(inv.available("SKU-A"), 3)

    def test_out_of_stock_reserves_nothing(self):
        inv = Inventory({"SKU-A": 1, "SKU-B": 9})
        o = order(items=[LineItem("SKU-B", "B", 2, Decimal("1")), LineItem("SKU-A", "A", 2, Decimal("1"))])
        with self.assertRaises(OutOfStock):
            inv.reserve(o)
        self.assertEqual(inv.available("SKU-B"), 9)

    def test_low_stock(self):
        self.assertEqual(Inventory({"A": 2, "B": 50}).low_stock(), ["A"])


class ShippingTests(unittest.TestCase):
    def test_route(self):
        self.assertEqual(route(customer(country="IN", tz="Asia/Kolkata")), "domestic")
        self.assertEqual(route(customer()), "international")

    def test_estimate(self):
        o = order(when=datetime(2026, 3, 2, 15, tzinfo=timezone.utc), method="express")
        self.assertEqual(estimated_delivery(o, customer()), date(2026, 3, 6))


class ValidationTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate_order(order(), customer()), [])

    def test_problems(self):
        o = order(status="lost", currency="XYZ", code="NOPE", items=[LineItem("S", "S", 0, Decimal("1"))])
        errors = validate_order(o, None)
        self.assertEqual(len(errors), 5)

    def test_vip_code(self):
        errors = validate_order(order(code="VIP20"), customer())
        self.assertEqual(errors, ["VIP20 used by non-VIP customer"])
