"""Order totals: discount first, then tax on the discounted amount, then
shipping (never taxed, never discounted)."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from .models import Customer, Order

DISCOUNT_CODES = {
    "WELCOME10": ("percent", Decimal("10")),
    "SPRING15": ("percent", Decimal("15")),
    "FLAT500": ("fixed", Decimal("500")),
    "VIP20": ("percent", Decimal("20")),
}
VIP_ONLY_CODES = {"VIP20"}

TAX_RATES = {
    "IN": Decimal("0.18"),
    "GB": Decimal("0.20"),
    "DE": Decimal("0.19"),
    "JP": Decimal("0.10"),
    "US": Decimal("0.00"),
}

SHIPPING_RATES = {
    "standard": Decimal("5.00"),
    "express": Decimal("15.00"),
    "pickup": Decimal("0.00"),
}
FREE_SHIPPING_THRESHOLD = Decimal("100.00")


class InvalidDiscount(ValueError):
    pass


@dataclass(frozen=True)
class Breakdown:
    subtotal: Decimal
    discount: Decimal
    taxable: Decimal
    tax: Decimal
    shipping: Decimal
    total: Decimal


def round_money(amount: Decimal) -> Decimal:
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def discount_amount(subtotal: Decimal, code: str | None, customer: Customer | None = None) -> Decimal:
    if not code:
        return Decimal("0")
    if code not in DISCOUNT_CODES:
        raise InvalidDiscount(code)
    if code in VIP_ONLY_CODES and (customer is None or customer.tier != "vip"):
        raise InvalidDiscount(f"{code} is for VIP customers only")
    kind, value = DISCOUNT_CODES[code]
    if kind == "percent":
        amount = subtotal * value / Decimal("100")
    else:
        amount = value
    return round_money(min(amount, subtotal))


def tax_rate(country: str) -> Decimal:
    return TAX_RATES.get(country, Decimal("0"))


def compute_tax(taxable: Decimal, country: str) -> Decimal:
    return round_money(taxable * tax_rate(country))


def shipping_cost(method: str, discounted_subtotal: Decimal) -> Decimal:
    if method not in SHIPPING_RATES:
        raise ValueError(f"unknown shipping method: {method}")
    if method == "standard" and discounted_subtotal >= FREE_SHIPPING_THRESHOLD:
        return Decimal("0.00")
    return SHIPPING_RATES[method]


def order_breakdown(order: Order, customer: Customer) -> Breakdown:
    subtotal = round_money(order.subtotal)
    discount = discount_amount(subtotal, order.discount_code, customer)
    taxable = subtotal - discount
    tax = compute_tax(taxable, customer.country)
    shipping = shipping_cost(order.shipping_method, taxable)
    total = round_money(taxable + tax + shipping)
    return Breakdown(subtotal, discount, taxable, tax, shipping, total)


def order_total(order: Order, customer: Customer) -> Decimal:
    return order_breakdown(order, customer).total
