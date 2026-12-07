from __future__ import annotations

import argparse
import sys
from datetime import datetime
from decimal import Decimal, InvalidOperation

from . import formatting, query
from .config import load_settings
from .export import export_orders
from .report import report
from .storage import NotFound, OrderStore
from .timeutil import parse_timestamp


def _decimal(value: str) -> Decimal:
    try:
        return Decimal(value)
    except InvalidOperation:
        raise argparse.ArgumentTypeError(f"not a number: {value}") from None


def build_parser(default_format: str, per_page: int) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="orders", description="Look up orders and build reports.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="list orders")
    p_list.add_argument("--status")
    p_list.add_argument("--customer", dest="customer_id")
    p_list.add_argument("--country")
    p_list.add_argument("--min-total", type=_decimal)
    p_list.add_argument("--sort", choices=query.SORT_KEYS, default="created")
    p_list.add_argument("--desc", action="store_true")
    p_list.add_argument("--page", type=int, default=1)
    p_list.add_argument("--per-page", type=int, default=per_page)
    p_list.add_argument("--format", choices=sorted(formatting.RENDERERS), default=default_format)

    p_show = sub.add_parser("show", help="show one order")
    p_show.add_argument("order_id")

    p_report = sub.add_parser("report", help="business report")
    p_report.add_argument("--format", choices=("text", "md", "json"), default="text")
    p_report.add_argument("--currency")
    p_report.add_argument("--now", help="report time, ISO 8601 (default: now)")

    p_export = sub.add_parser("export", help="write orders to a file")
    p_export.add_argument("path")
    p_export.add_argument("--status")

    return parser


def cmd_list(store: OrderStore, args) -> int:
    customers = store.customers()
    orders = query.filter_orders(
        store.all_orders(),
        customers,
        status=args.status,
        customer_id=args.customer_id,
        country=args.country,
        min_total=args.min_total,
    )
    orders = query.sort_orders(orders, customers, args.sort, args.desc)
    page = query.paginate(orders, args.page, args.per_page)
    rows = [formatting.order_row(o, customers[o.customer_id]) for o in page]
    print(formatting.render(rows, args.format))
    if args.format == "table" and orders:
        pages = query.page_count(len(orders), args.per_page)
        print(f"\npage {args.page} of {pages}, {len(orders)} orders")
    return 0


def cmd_show(store: OrderStore, args) -> int:
    try:
        order = store.get_order(args.order_id)
    except NotFound:
        print(f"no order {args.order_id}", file=sys.stderr)
        return 1
    print(formatting.order_detail(order, store.get_customer(order.customer_id)))
    return 0


def cmd_report(store: OrderStore, args, currency: str) -> int:
    now = parse_timestamp(args.now) if args.now else None
    print(report(store.all_orders(), store.customers(), args.format, args.currency or currency, now), end="")
    return 0


def cmd_export(store: OrderStore, args) -> int:
    orders = store.all_orders()
    if args.status:
        orders = [o for o in orders if o.status == args.status]
    n = export_orders(orders, store.customers(), args.path)
    print(f"wrote {n} orders to {args.path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    settings = load_settings()
    args = build_parser(settings.default_format, settings.per_page).parse_args(argv)
    store = OrderStore.load(settings.data_dir)
    if args.command == "list":
        return cmd_list(store, args)
    if args.command == "show":
        return cmd_show(store, args)
    if args.command == "report":
        return cmd_report(store, args, settings.report_currency)
    if args.command == "export":
        return cmd_export(store, args)
    return 2


if __name__ == "__main__":
    sys.exit(main())
