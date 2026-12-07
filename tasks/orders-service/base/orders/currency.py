from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

SYMBOLS = {"USD": "$", "INR": "₹", "GBP": "£", "EUR": "€", "JPY": "¥"}
DECIMALS = {"JPY": 0}

# Fixed rates to USD, refreshed by hand from the finance sheet.
RATES_TO_USD = {
    "USD": Decimal("1"),
    "INR": Decimal("0.012"),
    "GBP": Decimal("1.27"),
    "EUR": Decimal("1.08"),
    "JPY": Decimal("0.0067"),
}


class UnknownCurrency(ValueError):
    pass


def _check(code: str) -> None:
    if code not in RATES_TO_USD:
        raise UnknownCurrency(code)


def quantize(amount: Decimal, currency: str) -> Decimal:
    places = DECIMALS.get(currency, 2)
    exp = Decimal(1).scaleb(-places)
    return amount.quantize(exp, rounding=ROUND_HALF_UP)


def convert(amount: Decimal, source: str, target: str) -> Decimal:
    _check(source)
    _check(target)
    if source == target:
        return amount
    usd = amount * RATES_TO_USD[source]
    return quantize(usd / RATES_TO_USD[target], target)


def _group_digits(integer_part: str, currency: str) -> str:
    if currency == "INR" and len(integer_part) > 3:
        head, tail = integer_part[:-3], integer_part[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        return ",".join(groups + [tail])
    return f"{int(integer_part):,}"


def format_money(amount: Decimal, currency: str) -> str:
    _check(currency)
    value = quantize(amount, currency)
    sign = "-" if value < 0 else ""
    text = f"{abs(value):f}"
    if "." in text:
        integer_part, frac = text.split(".")
        frac = "." + frac
    else:
        integer_part, frac = text, ""
    return f"{sign}{SYMBOLS[currency]}{_group_digits(integer_part, currency)}{frac}"
