"""Business report: totals by month, customer, product, status, country,
plus discount and shipping mix. Everything is converted to one reporting
currency before it is added up."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from datetime import datetime
from decimal import Decimal

from .currency import convert, format_money
from .customers import country_name, display_name, repeat_customers
from .models import CLOSED_STATUSES, OPEN_STATUSES, STATUSES, Customer, Order
from .pricing import order_breakdown
from .timeutil import UTC, days_between, month_key

REVENUE_STATUSES = ("paid", "packed", "shipped", "delivered")
BAR_WIDTH = 30


# ---------------------------------------------------------------------------
# result types


@dataclass(frozen=True)
class MonthlyTotal:
    month: str
    orders: int
    revenue: Decimal


@dataclass(frozen=True)
class CustomerTotal:
    customer_id: str
    name: str
    orders: int
    revenue: Decimal


@dataclass(frozen=True)
class SkuTotal:
    sku: str
    name: str
    units: int
    revenue: Decimal


@dataclass(frozen=True)
class StatusCount:
    status: str
    orders: int
    share: Decimal


@dataclass(frozen=True)
class CountryTotal:
    country: str
    name: str
    orders: int
    revenue: Decimal
    tax: Decimal


@dataclass(frozen=True)
class DiscountUsage:
    code: str
    orders: int
    given: Decimal


@dataclass(frozen=True)
class OpenOrderAge:
    order_id: str
    status: str
    days_open: int


@dataclass
class Summary:
    currency: str
    generated_at: datetime
    order_count: int
    revenue: Decimal
    average_order_value: Decimal
    cancellation_rate: Decimal
    repeat_customer_rate: Decimal
    monthly: list[MonthlyTotal] = field(default_factory=list)
    top_customers: list[CustomerTotal] = field(default_factory=list)
    top_skus: list[SkuTotal] = field(default_factory=list)
    statuses: list[StatusCount] = field(default_factory=list)
    countries: list[CountryTotal] = field(default_factory=list)
    discounts: list[DiscountUsage] = field(default_factory=list)
    shipping_mix: dict[str, int] = field(default_factory=dict)
    oldest_open: list[OpenOrderAge] = field(default_factory=list)


# ---------------------------------------------------------------------------
# helpers


def _counts_toward_revenue(order: Order) -> bool:
    return order.status in REVENUE_STATUSES


def _in_currency(amount: Decimal, source: str, target: str) -> Decimal:
    return convert(amount, source, target)


def _order_value(order: Order, customer: Customer, currency: str) -> Decimal:
    total = order_breakdown(order, customer).total
    return _in_currency(total, order.currency, currency)


def _share(part: int, whole: int) -> Decimal:
    if whole == 0:
        return Decimal("0")
    return (Decimal(part) * 100 / Decimal(whole)).quantize(Decimal("0.1"))


def _revenue_orders(orders: list[Order]) -> list[Order]:
    return [o for o in orders if _counts_toward_revenue(o)]


# ---------------------------------------------------------------------------
# sections


def monthly_totals(orders: list[Order], customers: dict[str, Customer], currency: str) -> list[MonthlyTotal]:
    counts: Counter = Counter()
    revenue: dict[str, Decimal] = defaultdict(Decimal)
    for order in _revenue_orders(orders):
        key = month_key(order.created_at)
        counts[key] += 1
        revenue[key] += _order_value(order, customers[order.customer_id], currency)
    return [MonthlyTotal(m, counts[m], revenue[m]) for m in sorted(counts)]


def top_customers(
    orders: list[Order], customers: dict[str, Customer], currency: str, limit: int = 5
) -> list[CustomerTotal]:
    counts: Counter = Counter()
    revenue: dict[str, Decimal] = defaultdict(Decimal)
    for order in _revenue_orders(orders):
        customer = customers[order.customer_id]
        counts[customer.id] += 1
        revenue[customer.id] += _order_value(order, customer, currency)
    ranked = sorted(revenue, key=lambda cid: (-revenue[cid], cid))[:limit]
    return [
        CustomerTotal(cid, display_name(customers[cid]), counts[cid], revenue[cid])
        for cid in ranked
    ]


def top_skus(orders: list[Order], currency: str, limit: int = 5) -> list[SkuTotal]:
    units: Counter = Counter()
    revenue: dict[str, Decimal] = defaultdict(Decimal)
    names: dict[str, str] = {}
    for order in _revenue_orders(orders):
        for item in order.items:
            units[item.sku] += item.quantity
            revenue[item.sku] += _in_currency(item.subtotal, order.currency, currency)
            names[item.sku] = item.name
    ranked = sorted(units, key=lambda sku: (-units[sku], sku))[:limit]
    return [SkuTotal(sku, names[sku], units[sku], revenue[sku]) for sku in ranked]


def status_breakdown(orders: list[Order]) -> list[StatusCount]:
    counts = Counter(o.status for o in orders)
    total = len(orders)
    return [StatusCount(s, counts[s], _share(counts[s], total)) for s in STATUSES if counts[s]]


def country_breakdown(orders: list[Order], customers: dict[str, Customer], currency: str) -> list[CountryTotal]:
    counts: Counter = Counter()
    revenue: dict[str, Decimal] = defaultdict(Decimal)
    tax: dict[str, Decimal] = defaultdict(Decimal)
    for order in _revenue_orders(orders):
        customer = customers[order.customer_id]
        b = order_breakdown(order, customer)
        counts[customer.country] += 1
        revenue[customer.country] += _in_currency(b.total, order.currency, currency)
        tax[customer.country] += _in_currency(b.tax, order.currency, currency)
    ranked = sorted(counts, key=lambda c: (-revenue[c], c))
    return [CountryTotal(c, country_name(c), counts[c], revenue[c], tax[c]) for c in ranked]


def discount_usage(orders: list[Order], customers: dict[str, Customer], currency: str) -> list[DiscountUsage]:
    counts: Counter = Counter()
    given: dict[str, Decimal] = defaultdict(Decimal)
    for order in _revenue_orders(orders):
        if not order.discount_code:
            continue
        b = order_breakdown(order, customers[order.customer_id])
        counts[order.discount_code] += 1
        given[order.discount_code] += _in_currency(b.discount, order.currency, currency)
    return [DiscountUsage(code, counts[code], given[code]) for code in sorted(counts)]


def shipping_mix(orders: list[Order]) -> dict[str, int]:
    counts = Counter(o.shipping_method for o in orders if o.status not in ("cancelled",))
    return dict(sorted(counts.items()))


def oldest_open_orders(orders: list[Order], now: datetime, limit: int = 5) -> list[OpenOrderAge]:
    open_orders = [o for o in orders if o.status in OPEN_STATUSES]
    aged = sorted(open_orders, key=lambda o: o.created_at)[:limit]
    return [OpenOrderAge(o.id, o.status, days_between(o.created_at, now)) for o in aged]


def cancellation_rate(orders: list[Order]) -> Decimal:
    closed = [o for o in orders if o.status in CLOSED_STATUSES]
    cancelled = sum(1 for o in closed if o.status in ("cancelled", "refunded"))
    return _share(cancelled, len(closed))


def repeat_customer_rate(orders: list[Order]) -> Decimal:
    buyers = {o.customer_id for o in _revenue_orders(orders)}
    repeat = set(repeat_customers(_revenue_orders(orders)))
    return _share(len(repeat), len(buyers))


def total_revenue(orders: list[Order], customers: dict[str, Customer], currency: str) -> Decimal:
    return sum(
        (_order_value(o, customers[o.customer_id], currency) for o in _revenue_orders(orders)),
        Decimal("0"),
    )


def average_order_value(orders: list[Order], customers: dict[str, Customer], currency: str) -> Decimal:
    counted = _revenue_orders(orders)
    if not counted:
        return Decimal("0")
    total = total_revenue(orders, customers, currency)
    return (total / len(counted)).quantize(Decimal("0.01"))


# ---------------------------------------------------------------------------
# summary


def build_summary(
    orders: list[Order],
    customers: dict[str, Customer],
    currency: str = "USD",
    now: datetime | None = None,
) -> Summary:
    now = now or datetime.now(UTC)
    return Summary(
        currency=currency,
        generated_at=now,
        order_count=len(orders),
        revenue=total_revenue(orders, customers, currency),
        average_order_value=average_order_value(orders, customers, currency),
        cancellation_rate=cancellation_rate(orders),
        repeat_customer_rate=repeat_customer_rate(orders),
        monthly=monthly_totals(orders, customers, currency),
        top_customers=top_customers(orders, customers, currency),
        top_skus=top_skus(orders, currency),
        statuses=status_breakdown(orders),
        countries=country_breakdown(orders, customers, currency),
        discounts=discount_usage(orders, customers, currency),
        shipping_mix=shipping_mix(orders),
        oldest_open=oldest_open_orders(orders, now),
    )


# ---------------------------------------------------------------------------
# text rendering


def _bar(value: Decimal, biggest: Decimal) -> str:
    if biggest <= 0:
        return ""
    filled = int((value / biggest) * BAR_WIDTH)
    return "#" * filled


def _pct(value: Decimal) -> str:
    return f"{value}%"


def _text_heading(title: str) -> list[str]:
    return ["", title, "-" * len(title)]


def _text_overview(s: Summary) -> list[str]:
    money = lambda v: format_money(v, s.currency)
    return [
        f"Orders report ({s.currency}), generated {s.generated_at.strftime('%Y-%m-%d %H:%M')} UTC",
        "",
        f"Orders:              {s.order_count}",
        f"Revenue:             {money(s.revenue)}",
        f"Average order:       {money(s.average_order_value)}",
        f"Cancelled/refunded:  {_pct(s.cancellation_rate)} of closed orders",
        f"Repeat customers:    {_pct(s.repeat_customer_rate)}",
    ]


def _text_monthly(s: Summary) -> list[str]:
    lines = _text_heading("By month")
    biggest = max((m.revenue for m in s.monthly), default=Decimal("0"))
    for m in s.monthly:
        amount = format_money(m.revenue, s.currency)
        lines.append(f"{m.month}  {m.orders:>3} orders  {amount:>14}  {_bar(m.revenue, biggest)}")
    return lines


def _text_customers(s: Summary) -> list[str]:
    lines = _text_heading("Top customers")
    for i, c in enumerate(s.top_customers, 1):
        amount = format_money(c.revenue, s.currency)
        lines.append(f"{i}. {c.name:<28} {c.orders:>3} orders  {amount:>14}")
    return lines


def _text_skus(s: Summary) -> list[str]:
    lines = _text_heading("Top products")
    for i, k in enumerate(s.top_skus, 1):
        amount = format_money(k.revenue, s.currency)
        lines.append(f"{i}. {k.name:<28} {k.units:>4} units  {amount:>14}")
    return lines


def _text_statuses(s: Summary) -> list[str]:
    lines = _text_heading("Status")
    for st in s.statuses:
        lines.append(f"{st.status:<10} {st.orders:>4}  {_pct(st.share):>6}")
    return lines


def _text_countries(s: Summary) -> list[str]:
    lines = _text_heading("By country")
    for c in s.countries:
        revenue = format_money(c.revenue, s.currency)
        tax = format_money(c.tax, s.currency)
        lines.append(f"{c.name:<16} {c.orders:>3} orders  {revenue:>14}  tax {tax:>12}")
    return lines


def _text_discounts(s: Summary) -> list[str]:
    lines = _text_heading("Discount codes")
    if not s.discounts:
        return lines + ["none used"]
    for d in s.discounts:
        lines.append(f"{d.code:<10} {d.orders:>3} orders  {format_money(d.given, s.currency):>12} off")
    return lines


def _text_shipping(s: Summary) -> list[str]:
    lines = _text_heading("Shipping")
    total = sum(s.shipping_mix.values())
    for method, n in s.shipping_mix.items():
        lines.append(f"{method:<10} {n:>4}  {_pct(_share(n, total)):>6}")
    return lines


def _text_open(s: Summary) -> list[str]:
    lines = _text_heading("Oldest open orders")
    if not s.oldest_open:
        return lines + ["none"]
    for o in s.oldest_open:
        lines.append(f"{o.order_id:<10} {o.status:<8} open {o.days_open} days")
    return lines


TEXT_SECTIONS = (
    _text_overview,
    _text_monthly,
    _text_customers,
    _text_skus,
    _text_statuses,
    _text_countries,
    _text_discounts,
    _text_shipping,
    _text_open,
)


def render_text(summary: Summary) -> str:
    lines: list[str] = []
    for section in TEXT_SECTIONS:
        lines.extend(section(summary))
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# markdown rendering


def _md_table(headers: list[str], rows: list[list[str]]) -> list[str]:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return out


def _md_overview(s: Summary) -> list[str]:
    money = lambda v: format_money(v, s.currency)
    return [
        f"# Orders report ({s.currency})",
        "",
        f"Generated {s.generated_at.strftime('%Y-%m-%d %H:%M')} UTC.",
        "",
        *_md_table(
            ["Orders", "Revenue", "Average order", "Cancelled/refunded", "Repeat customers"],
            [[
                str(s.order_count),
                money(s.revenue),
                money(s.average_order_value),
                _pct(s.cancellation_rate),
                _pct(s.repeat_customer_rate),
            ]],
        ),
    ]


def _md_monthly(s: Summary) -> list[str]:
    rows = [[m.month, str(m.orders), format_money(m.revenue, s.currency)] for m in s.monthly]
    return ["", "## By month", "", *_md_table(["Month", "Orders", "Revenue"], rows)]


def _md_customers(s: Summary) -> list[str]:
    rows = [[c.name, str(c.orders), format_money(c.revenue, s.currency)] for c in s.top_customers]
    return ["", "## Top customers", "", *_md_table(["Customer", "Orders", "Revenue"], rows)]


def _md_skus(s: Summary) -> list[str]:
    rows = [[k.name, k.sku, str(k.units), format_money(k.revenue, s.currency)] for k in s.top_skus]
    return ["", "## Top products", "", *_md_table(["Product", "SKU", "Units", "Revenue"], rows)]


def _md_statuses(s: Summary) -> list[str]:
    rows = [[st.status, str(st.orders), _pct(st.share)] for st in s.statuses]
    return ["", "## Status", "", *_md_table(["Status", "Orders", "Share"], rows)]


def _md_countries(s: Summary) -> list[str]:
    rows = [
        [c.name, str(c.orders), format_money(c.revenue, s.currency), format_money(c.tax, s.currency)]
        for c in s.countries
    ]
    return ["", "## By country", "", *_md_table(["Country", "Orders", "Revenue", "Tax"], rows)]


def _md_discounts(s: Summary) -> list[str]:
    if not s.discounts:
        return ["", "## Discount codes", "", "None used."]
    rows = [[d.code, str(d.orders), format_money(d.given, s.currency)] for d in s.discounts]
    return ["", "## Discount codes", "", *_md_table(["Code", "Orders", "Given"], rows)]


def _md_shipping(s: Summary) -> list[str]:
    total = sum(s.shipping_mix.values())
    rows = [[m, str(n), _pct(_share(n, total))] for m, n in s.shipping_mix.items()]
    return ["", "## Shipping", "", *_md_table(["Method", "Orders", "Share"], rows)]


def _md_open(s: Summary) -> list[str]:
    if not s.oldest_open:
        return ["", "## Oldest open orders", "", "None."]
    rows = [[o.order_id, o.status, str(o.days_open)] for o in s.oldest_open]
    return ["", "## Oldest open orders", "", *_md_table(["Order", "Status", "Days open"], rows)]


MARKDOWN_SECTIONS = (
    _md_overview,
    _md_monthly,
    _md_customers,
    _md_skus,
    _md_statuses,
    _md_countries,
    _md_discounts,
    _md_shipping,
    _md_open,
)


def render_markdown(summary: Summary) -> str:
    lines: list[str] = []
    for section in MARKDOWN_SECTIONS:
        lines.extend(section(summary))
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# json rendering


def _jsonable(value):
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, datetime):
        return value.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    if isinstance(value, dict):
        return {k: _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    return value


def summary_to_dict(summary: Summary) -> dict:
    return _jsonable(asdict(summary))


def render_json(summary: Summary) -> str:
    return json.dumps(summary_to_dict(summary), indent=2, ensure_ascii=False) + "\n"


# ---------------------------------------------------------------------------
# entry point


REPORT_FORMATS = {"text": render_text, "md": render_markdown, "json": render_json}


def render_report(summary: Summary, fmt: str = "text") -> str:
    try:
        return REPORT_FORMATS[fmt](summary)
    except KeyError:
        raise ValueError(f"unknown report format: {fmt}") from None


def report(
    orders: list[Order],
    customers: dict[str, Customer],
    fmt: str = "text",
    currency: str = "USD",
    now: datetime | None = None,
) -> str:
    return render_report(build_summary(orders, customers, currency, now), fmt)
