"""A bigger dataset for the t8 speed check: N orders, M customers, deterministic.

usage: python3 hidden/bigdata.py DEST_DIR [ORDERS] [CUSTOMERS]
"""
import json
import random
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

COUNTRIES = [("IN", "Asia/Kolkata", "INR", 83), ("US", "America/New_York", "USD", 1),
             ("GB", "Europe/London", "GBP", 0.79), ("DE", "Europe/Berlin", "EUR", 0.93),
             ("JP", "Asia/Tokyo", "JPY", 150)]
PRODUCTS = [("SKU-TEE-01", "Cotton tee", 18), ("SKU-HOOD-02", "Fleece hoodie", 54),
            ("SKU-JEAN-03", "Straight jeans", 62), ("SKU-CAP-04", "Canvas cap", 15),
            ("SKU-SOCK-05", "Wool socks (3 pack)", 12), ("SKU-JKT-06", "Rain jacket", 120),
            ("SKU-BAG-07", "Tote bag", 22), ("SKU-SHRT-08", "Linen shirt", 48)]
STATUSES = ["delivered"] * 10 + ["shipped"] * 4 + ["paid"] * 3 + ["packed"] * 2 + ["pending"] * 2 + ["cancelled"] * 2 + ["refunded"]


def build(dest, n_orders=4000, n_customers=400):
    rng = random.Random(11)
    customers = []
    for i in range(1, n_customers + 1):
        code, tz, cur, _ = rng.choice(COUNTRIES)
        tier = "vip" if rng.random() < 0.1 else "standard"
        customers.append({"id": f"C{i:04d}", "name": f"Customer {i}", "email": f"c{i}@example.com",
                          "country": code, "timezone": tz, "tier": tier})
    by_country = {c[0]: c for c in COUNTRIES}
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    orders = []
    for _ in range(n_orders):
        c = rng.choice(customers)
        _, _, cur, factor = by_country[c["country"]]
        items = []
        for sku, name, usd in rng.sample(PRODUCTS, rng.randint(1, 3)):
            v = usd * factor
            items.append({"sku": sku, "name": name, "quantity": rng.randint(1, 3),
                          "unit_price": f"{round(v):d}" if cur == "JPY" else f"{v:.2f}"})
        roll = rng.random()
        code = None
        if roll < 0.12: code = "WELCOME10"
        elif roll < 0.22: code = "SPRING15"
        elif roll < 0.27 and cur == "INR": code = "FLAT500"
        elif roll < 0.33 and c["tier"] == "vip": code = "VIP20"
        orders.append({"id": None, "customer_id": c["id"],
                       "created_at": start + timedelta(minutes=rng.randrange(0, 365 * 24 * 60)),
                       "status": rng.choice(STATUSES), "currency": cur, "items": items,
                       "discount_code": code, "shipping_method": rng.choice(["standard"] * 6 + ["express"] * 3),
                       "notes": ""})
    orders.sort(key=lambda o: o["created_at"])
    for i, o in enumerate(orders, 100001):
        o["id"] = f"ORD-{i}"
        o["created_at"] = o["created_at"].strftime("%Y-%m-%dT%H:%M:%SZ")
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "orders.json").write_text(json.dumps(orders, indent=1))
    (dest / "customers.json").write_text(json.dumps(customers, indent=1))


if __name__ == "__main__":
    a = sys.argv[1:]
    build(a[0], *(int(x) for x in a[1:]))
