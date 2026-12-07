from datetime import datetime, timezone
from decimal import Decimal

from orders.models import Customer, LineItem, Order
from orders.storage import OrderStore


def store() -> OrderStore:
    return OrderStore.load()


def customer(country="US", tz="America/New_York", tier="standard", cid="T1") -> Customer:
    return Customer(cid, "Test Person", "test@example.com", country, tz, tier)


def order(cid="T1", when=None, status="paid", currency="USD", items=None, code=None, method="standard", oid="T-1") -> Order:
    when = when or datetime(2026, 2, 10, 15, 0, tzinfo=timezone.utc)
    items = items or [LineItem("SKU-A", "Thing", 2, Decimal("20.00"))]
    return Order(oid, cid, when, status, currency, items, code, method)
