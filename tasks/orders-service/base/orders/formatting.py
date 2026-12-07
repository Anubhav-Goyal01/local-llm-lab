from __future__ import annotations

import csv
import io
import json

from .currency import format_money
from .models import Customer, Order
from .pricing import order_breakdown
from .timeutil import format_date, local_date

COLUMNS = ("id", "date", "customer", "country", "status", "items", "total")


def order_row(order: Order, customer: Customer) -> dict[str, str]:
    breakdown = order_breakdown(order, customer)
    return {
        "id": order.id,
        "date": format_date(local_date(order.created_at, customer.timezone)),
        "customer": customer.name,
        "country": customer.country,
        "status": order.status,
        "items": str(order.item_count),
        "total": format_money(breakdown.total, order.currency),
    }


def render_table(rows: list[dict[str, str]]) -> str:
    if not rows:
        return "no orders"
    widths = {c: max(len(c), *(len(r[c]) for r in rows)) for c in COLUMNS}
    header = "  ".join(c.ljust(widths[c]) for c in COLUMNS)
    rule = "  ".join("-" * widths[c] for c in COLUMNS)
    body = ["  ".join(r[c].ljust(widths[c]) for c in COLUMNS) for r in rows]
    return "\n".join([header, rule, *body])


def render_json(rows: list[dict[str, str]]) -> str:
    return json.dumps(rows, indent=2, ensure_ascii=False)


def render_csv(rows: list[dict[str, str]]) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=COLUMNS)
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


RENDERERS = {"table": render_table, "json": render_json, "csv": render_csv}


def render(rows: list[dict[str, str]], fmt: str) -> str:
    try:
        return RENDERERS[fmt](rows)
    except KeyError:
        raise ValueError(f"unknown format: {fmt}") from None


def order_detail(order: Order, customer: Customer) -> str:
    b = order_breakdown(order, customer)
    money = lambda v: format_money(v, order.currency)
    lines = [
        f"Order {order.id}",
        f"Customer: {customer.name} <{customer.email}> ({customer.country})",
        f"Placed: {format_date(local_date(order.created_at, customer.timezone))}",
        f"Status: {order.status}",
        "",
    ]
    for item in order.items:
        lines.append(f"  {item.quantity} x {item.name} ({item.sku})  {money(item.subtotal)}")
    lines += [
        "",
        f"Subtotal: {money(b.subtotal)}",
        f"Discount: -{money(b.discount)}" + (f" ({order.discount_code})" if order.discount_code else ""),
        f"Tax: {money(b.tax)}",
        f"Shipping: {money(b.shipping)} ({order.shipping_method})",
        f"Total: {money(b.total)}",
    ]
    if order.notes:
        lines += ["", f"Notes: {order.notes}"]
    return "\n".join(lines)
