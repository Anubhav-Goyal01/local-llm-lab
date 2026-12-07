from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from .models import Order

TRANSITIONS = {
    "pending": {"paid", "cancelled"},
    "paid": {"packed", "refunded", "cancelled"},
    "packed": {"shipped", "refunded"},
    "shipped": {"delivered"},
    "delivered": {"refunded"},
    "cancelled": set(),
    "refunded": set(),
}


class InvalidTransition(ValueError):
    pass


@dataclass(frozen=True)
class StatusChange:
    order_id: str
    old: str
    new: str
    at: datetime


def can_transition(old: str, new: str) -> bool:
    return new in TRANSITIONS.get(old, set())


def transition(order: Order, new: str, at: datetime) -> StatusChange:
    if not can_transition(order.status, new):
        raise InvalidTransition(f"{order.id}: {order.status} -> {new}")
    change = StatusChange(order.id, order.status, new, at)
    order.status = new
    return change
