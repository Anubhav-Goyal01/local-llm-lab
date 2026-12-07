from __future__ import annotations

from datetime import date

from .models import Customer, Order
from .timeutil import add_business_days, local_date

TRANSIT_DAYS = {
    ("standard", "domestic"): 5,
    ("standard", "international"): 10,
    ("express", "domestic"): 2,
    ("express", "international"): 4,
    ("pickup", "domestic"): 1,
}
WAREHOUSE_COUNTRY = "IN"


def route(customer: Customer) -> str:
    return "domestic" if customer.country == WAREHOUSE_COUNTRY else "international"


def transit_days(method: str, customer: Customer) -> int:
    key = (method, route(customer))
    if key not in TRANSIT_DAYS:
        raise ValueError(f"{method} is not available for {route(customer)} orders")
    return TRANSIT_DAYS[key]


def estimated_delivery(order: Order, customer: Customer) -> date:
    placed = local_date(order.created_at, customer.timezone)
    return add_business_days(placed, transit_days(order.shipping_method, customer))


def can_ship(order: Order) -> bool:
    return order.status in ("paid", "packed")
