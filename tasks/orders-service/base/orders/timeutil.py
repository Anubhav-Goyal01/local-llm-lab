"""Time helpers. Order timestamps are stored in UTC; anything shown to a
customer is converted to the customer's own timezone first."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

UTC = timezone.utc
DATE_FORMAT = "%Y-%m-%d"


def parse_timestamp(value: str) -> datetime:
    """Parse an ISO 8601 timestamp. Naive values are treated as UTC."""
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def format_timestamp(dt: datetime) -> str:
    return dt.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_date(value: str) -> date:
    return datetime.strptime(value, DATE_FORMAT).date()


def format_date(d: date) -> str:
    return d.strftime(DATE_FORMAT)


def to_local(dt: datetime, tz_name: str) -> datetime:
    return dt.astimezone(ZoneInfo(tz_name))


def local_date(dt: datetime, tz_name: str) -> date:
    """The calendar date of `dt` as seen in `tz_name`."""
    return to_local(dt, tz_name).date()


def month_key(dt: datetime) -> str:
    return dt.astimezone(UTC).strftime("%Y-%m")


def add_business_days(start: date, days: int) -> date:
    current = start
    added = 0
    while added < days:
        current += timedelta(days=1)
        if current.weekday() < 5:
            added += 1
    return current


def days_between(a: datetime, b: datetime) -> int:
    return abs(b.astimezone(UTC) - a.astimezone(UTC)).days
