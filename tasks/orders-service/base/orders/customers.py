from __future__ import annotations

from collections import Counter

from .models import Customer, Order

COUNTRY_NAMES = {
    "IN": "India",
    "US": "United States",
    "GB": "United Kingdom",
    "DE": "Germany",
    "JP": "Japan",
}


def country_name(code: str) -> str:
    return COUNTRY_NAMES.get(code, code)


def display_name(customer: Customer) -> str:
    if customer.tier == "vip":
        return f"{customer.name} (VIP)"
    return customer.name


def order_counts(orders: list[Order]) -> Counter:
    return Counter(o.customer_id for o in orders)


def repeat_customers(orders: list[Order], minimum: int = 2) -> list[str]:
    counts = order_counts(orders)
    return sorted(cid for cid, n in counts.items() if n >= minimum)


def find_customer(customers: dict[str, Customer], query: str) -> list[Customer]:
    q = query.lower()
    return [
        c
        for c in customers.values()
        if q in c.name.lower() or q in c.email.lower() or q == c.id.lower()
    ]
