from __future__ import annotations

from collections import defaultdict

from .models import Order


class OutOfStock(Exception):
    def __init__(self, sku: str, wanted: int, available: int):
        super().__init__(f"{sku}: wanted {wanted}, only {available} left")
        self.sku = sku
        self.wanted = wanted
        self.available = available


class Inventory:
    def __init__(self, stock: dict[str, int]):
        self._stock = dict(stock)
        self._reserved: dict[str, int] = defaultdict(int)

    def available(self, sku: str) -> int:
        return self._stock.get(sku, 0) - self._reserved[sku]

    def reserve(self, order: Order) -> None:
        for item in order.items:
            if self.available(item.sku) < item.quantity:
                raise OutOfStock(item.sku, item.quantity, self.available(item.sku))
        for item in order.items:
            self._reserved[item.sku] += item.quantity

    def release(self, order: Order) -> None:
        for item in order.items:
            self._reserved[item.sku] = max(0, self._reserved[item.sku] - item.quantity)

    def commit(self, order: Order) -> None:
        for item in order.items:
            self._stock[item.sku] -= item.quantity
            self._reserved[item.sku] = max(0, self._reserved[item.sku] - item.quantity)

    def low_stock(self, threshold: int = 5) -> list[str]:
        return sorted(sku for sku in self._stock if self.available(sku) <= threshold)
