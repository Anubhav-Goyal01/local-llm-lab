from __future__ import annotations

from .currency import RATES_TO_USD
from .models import STATUSES, Customer, Order
from .pricing import DISCOUNT_CODES, SHIPPING_RATES, VIP_ONLY_CODES


def validate_order(order: Order, customer: Customer | None) -> list[str]:
    errors = []
    if customer is None:
        errors.append(f"unknown customer {order.customer_id}")
    if order.status not in STATUSES:
        errors.append(f"unknown status {order.status}")
    if order.currency not in RATES_TO_USD:
        errors.append(f"unknown currency {order.currency}")
    if order.shipping_method not in SHIPPING_RATES:
        errors.append(f"unknown shipping method {order.shipping_method}")
    if not order.items:
        errors.append("order has no items")
    for item in order.items:
        if item.quantity <= 0:
            errors.append(f"{item.sku}: quantity must be positive")
        if item.unit_price < 0:
            errors.append(f"{item.sku}: negative price")
    if order.discount_code:
        if order.discount_code not in DISCOUNT_CODES:
            errors.append(f"unknown discount code {order.discount_code}")
        elif order.discount_code in VIP_ONLY_CODES and customer and customer.tier != "vip":
            errors.append(f"{order.discount_code} used by non-VIP customer")
    return errors
