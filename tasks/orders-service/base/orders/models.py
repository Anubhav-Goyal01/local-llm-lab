from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal

STATUSES = ("pending", "paid", "packed", "shipped", "delivered", "cancelled", "refunded")
OPEN_STATUSES = ("pending", "paid", "packed")
CLOSED_STATUSES = ("delivered", "cancelled", "refunded")


@dataclass(frozen=True)
class Customer:
    id: str
    name: str
    email: str
    country: str
    timezone: str
    tier: str = "standard"


@dataclass(frozen=True)
class LineItem:
    sku: str
    name: str
    quantity: int
    unit_price: Decimal

    @property
    def subtotal(self) -> Decimal:
        return self.unit_price * self.quantity


@dataclass
class Order:
    id: str
    customer_id: str
    created_at: datetime
    status: str
    currency: str
    items: list[LineItem] = field(default_factory=list)
    discount_code: str | None = None
    shipping_method: str = "standard"
    notes: str = ""

    @property
    def subtotal(self) -> Decimal:
        return sum((item.subtotal for item in self.items), Decimal("0"))

    @property
    def item_count(self) -> int:
        return sum(item.quantity for item in self.items)

    @property
    def is_open(self) -> bool:
        return self.status in OPEN_STATUSES

    def skus(self) -> list[str]:
        return [item.sku for item in self.items]
