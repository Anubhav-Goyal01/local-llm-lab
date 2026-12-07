from __future__ import annotations

from collections.abc import Iterable
from decimal import Decimal

from .models import Customer, Order
from .pricing import order_total

SORT_KEYS = ("created", "total", "items", "id")


def filter_orders(
    orders: Iterable[Order],
    customers: dict[str, Customer],
    *,
    status: str | None = None,
    customer_id: str | None = None,
    country: str | None = None,
    min_total: Decimal | None = None,
) -> list[Order]:
    result = []
    for order in orders:
        customer = customers[order.customer_id]
        if status and order.status != status:
            continue
        if customer_id and order.customer_id != customer_id:
            continue
        if country and customer.country != country:
            continue
        if min_total is not None and order_total(order, customer) < min_total:
            continue
        result.append(order)
    return result


def sort_orders(orders: list[Order], customers: dict[str, Customer], key: str = "created", reverse: bool = False) -> list[Order]:
    if key not in SORT_KEYS:
        raise ValueError(f"unknown sort key: {key}")
    if key == "created":
        fn = lambda o: o.created_at
    elif key == "total":
        fn = lambda o: order_total(o, customers[o.customer_id])
    elif key == "items":
        fn = lambda o: o.item_count
    else:
        fn = lambda o: o.id
    return sorted(orders, key=fn, reverse=reverse)


def paginate(items: list, page: int, per_page: int) -> list:
    if page < 1 or per_page < 1:
        raise ValueError("page and per_page start at 1")
    start = (page - 1) * per_page
    return items[start : start + per_page]


def page_count(total: int, per_page: int) -> int:
    return max(1, -(-total // per_page))
