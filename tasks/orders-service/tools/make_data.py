"""Generates base/data/*.json. Deterministic: same output every run."""
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

rng = random.Random(7)
out = Path(__file__).resolve().parent.parent / "base" / "data"

customers = [
    ("C001", "Aarav Mehta", "IN", "Asia/Kolkata", "vip"),
    ("C002", "Priya Nair", "IN", "Asia/Kolkata", "standard"),
    ("C003", "Rohan Gupta", "IN", "Asia/Kolkata", "standard"),
    ("C004", "Ishita Rao", "IN", "Asia/Kolkata", "standard"),
    ("C005", "Emily Carter", "US", "America/New_York", "standard"),
    ("C006", "Jake Morales", "US", "America/Los_Angeles", "vip"),
    ("C007", "Hannah Lee", "US", "America/Chicago", "standard"),
    ("C008", "Oliver Bennett", "GB", "Europe/London", "standard"),
    ("C009", "Sophie Turner", "GB", "Europe/London", "standard"),
    ("C010", "Lukas Weber", "DE", "Europe/Berlin", "standard"),
    ("C011", "Mia Schneider", "DE", "Europe/Berlin", "vip"),
    ("C012", "Yuki Tanaka", "JP", "Asia/Tokyo", "standard"),
]
currency = {"IN": "INR", "US": "USD", "GB": "GBP", "DE": "EUR", "JP": "JPY"}
factor = {"INR": 83, "USD": 1, "GBP": 0.79, "EUR": 0.93, "JPY": 150}
products = [
    ("SKU-TEE-01", "Cotton tee", 18), ("SKU-HOOD-02", "Fleece hoodie", 54),
    ("SKU-JEAN-03", "Straight jeans", 62), ("SKU-CAP-04", "Canvas cap", 15),
    ("SKU-SOCK-05", "Wool socks (3 pack)", 12), ("SKU-JKT-06", "Rain jacket", 120),
    ("SKU-BAG-07", "Tote bag", 22), ("SKU-SHRT-08", "Linen shirt", 48),
]
statuses = ["delivered"] * 10 + ["shipped"] * 4 + ["paid"] * 3 + ["packed"] * 2 + ["pending"] * 2 + ["cancelled"] * 2 + ["refunded"]
methods = ["standard"] * 6 + ["express"] * 3 + ["pickup"]

def price(usd, cur):
    v = usd * factor[cur]
    return f"{round(v):d}" if cur == "JPY" else f"{v:.2f}"

orders = []
start = datetime(2026, 1, 3, tzinfo=timezone.utc)
for n in range(72):
    cid, name, country, tz, tier = rng.choice(customers)
    cur = currency[country]
    created = start + timedelta(minutes=rng.randrange(0, 115 * 24 * 60))
    items = []
    for sku, pname, usd in rng.sample(products, rng.randint(1, 3)):
        items.append({"sku": sku, "name": pname, "quantity": rng.randint(1, 3), "unit_price": price(usd, cur)})
    code = None
    roll = rng.random()
    if roll < 0.12: code = "WELCOME10"
    elif roll < 0.22: code = "SPRING15"
    elif roll < 0.27 and cur == "INR": code = "FLAT500"
    elif roll < 0.33 and tier == "vip": code = "VIP20"
    method = rng.choice(methods)
    if method == "pickup" and country != "IN":
        method = "standard"
    orders.append({"id": None, "customer_id": cid, "created_at": created, "status": rng.choice(statuses),
                   "currency": cur, "items": items, "discount_code": code, "shipping_method": method, "notes": ""})

# fixed cases near midnight
orders.append({"id": None, "customer_id": "C002", "created_at": datetime(2026, 3, 10, 20, 15, tzinfo=timezone.utc),
               "status": "delivered", "currency": "INR",
               "items": [{"sku": "SKU-JKT-06", "name": "Rain jacket", "quantity": 1, "unit_price": price(120, "INR")}],
               "discount_code": None, "shipping_method": "express", "notes": "gift wrap"})
orders.append({"id": None, "customer_id": "C005", "created_at": datetime(2026, 3, 12, 2, 30, tzinfo=timezone.utc),
               "status": "shipped", "currency": "USD",
               "items": [{"sku": "SKU-HOOD-02", "name": "Fleece hoodie", "quantity": 2, "unit_price": "54.00"}],
               "discount_code": "WELCOME10", "shipping_method": "standard", "notes": ""})

orders.sort(key=lambda o: o["created_at"])
for i, o in enumerate(orders, 1001):
    o["id"] = f"ORD-{i}"
    o["created_at"] = o["created_at"].strftime("%Y-%m-%dT%H:%M:%SZ")

out.mkdir(parents=True, exist_ok=True)
(out / "orders.json").write_text(json.dumps(orders, indent=2, ensure_ascii=False) + "\n")
(out / "customers.json").write_text(json.dumps([
    {"id": c[0], "name": c[1], "email": c[1].split()[0].lower() + "@example.com", "country": c[2], "timezone": c[3], "tier": c[4]}
    for c in customers], indent=2) + "\n")
print(len(orders), "orders")
