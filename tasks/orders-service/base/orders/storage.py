from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

from .models import Customer, LineItem, Order
from .timeutil import format_timestamp, parse_timestamp

DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "data"


class NotFound(KeyError):
    pass


def _item_from_dict(raw: dict) -> LineItem:
    return LineItem(
        sku=raw["sku"],
        name=raw["name"],
        quantity=int(raw["quantity"]),
        unit_price=Decimal(str(raw["unit_price"])),
    )


def _order_from_dict(raw: dict) -> Order:
    return Order(
        id=raw["id"],
        customer_id=raw["customer_id"],
        created_at=parse_timestamp(raw["created_at"]),
        status=raw["status"],
        currency=raw["currency"],
        items=[_item_from_dict(i) for i in raw["items"]],
        discount_code=raw.get("discount_code"),
        shipping_method=raw.get("shipping_method", "standard"),
        notes=raw.get("notes", ""),
    )


def _customer_from_dict(raw: dict) -> Customer:
    return Customer(
        id=raw["id"],
        name=raw["name"],
        email=raw["email"],
        country=raw["country"],
        timezone=raw["timezone"],
        tier=raw.get("tier", "standard"),
    )


def order_to_dict(order: Order) -> dict:
    return {
        "id": order.id,
        "customer_id": order.customer_id,
        "created_at": format_timestamp(order.created_at),
        "status": order.status,
        "currency": order.currency,
        "items": [
            {"sku": i.sku, "name": i.name, "quantity": i.quantity, "unit_price": str(i.unit_price)}
            for i in order.items
        ],
        "discount_code": order.discount_code,
        "shipping_method": order.shipping_method,
        "notes": order.notes,
    }


class OrderStore:
    def __init__(self, orders: list[Order], customers: list[Customer]):
        self._orders = {o.id: o for o in orders}
        self._customers = {c.id: c for c in customers}

    @classmethod
    def load(cls, data_dir: Path | str = DEFAULT_DATA_DIR) -> "OrderStore":
        data_dir = Path(data_dir)
        orders_raw = json.loads((data_dir / "orders.json").read_text())
        customers_raw = json.loads((data_dir / "customers.json").read_text())
        return cls(
            [_order_from_dict(o) for o in orders_raw],
            [_customer_from_dict(c) for c in customers_raw],
        )

    def all_orders(self) -> list[Order]:
        return sorted(self._orders.values(), key=lambda o: o.created_at)

    def get_order(self, order_id: str) -> Order:
        try:
            return self._orders[order_id]
        except KeyError:
            raise NotFound(order_id) from None

    def customers(self) -> dict[str, Customer]:
        return dict(self._customers)

    def get_customer(self, customer_id: str) -> Customer:
        try:
            return self._customers[customer_id]
        except KeyError:
            raise NotFound(customer_id) from None

    def orders_for(self, customer_id: str) -> list[Order]:
        return [o for o in self.all_orders() if o.customer_id == customer_id]

    def save(self, data_dir: Path | str) -> None:
        data_dir = Path(data_dir)
        data_dir.mkdir(parents=True, exist_ok=True)
        (data_dir / "orders.json").write_text(
            json.dumps([order_to_dict(o) for o in self.all_orders()], indent=2, ensure_ascii=False)
        )
