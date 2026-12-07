from __future__ import annotations

import json
from pathlib import Path

from .formatting import order_row, render_csv
from .models import Customer, Order
from .storage import order_to_dict


def export_orders(orders: list[Order], customers: dict[str, Customer], path: str | Path) -> int:
    path = Path(path)
    if path.suffix == ".csv":
        rows = [order_row(o, customers[o.customer_id]) for o in orders]
        path.write_text(render_csv(rows))
    elif path.suffix == ".json":
        path.write_text(json.dumps([order_to_dict(o) for o in orders], indent=2, ensure_ascii=False))
    else:
        raise ValueError(f"export to .csv or .json, not {path.suffix or 'no extension'}")
    return len(orders)
