import unittest
from datetime import date, datetime, timezone

from orders.timeutil import add_business_days, days_between, format_timestamp, month_key, parse_date, parse_timestamp


class TimeutilTests(unittest.TestCase):
    def test_parse_z_suffix(self):
        dt = parse_timestamp("2026-02-01T10:30:00Z")
        self.assertEqual(dt, datetime(2026, 2, 1, 10, 30, tzinfo=timezone.utc))

    def test_parse_offset_is_converted_to_utc(self):
        dt = parse_timestamp("2026-02-01T10:30:00+02:00")
        self.assertEqual(dt.hour, 8)
        self.assertEqual(dt.tzinfo, timezone.utc)

    def test_naive_is_utc(self):
        self.assertEqual(parse_timestamp("2026-02-01T10:30:00").tzinfo, timezone.utc)

    def test_format_round_trip(self):
        self.assertEqual(format_timestamp(parse_timestamp("2026-02-01T10:30:00Z")), "2026-02-01T10:30:00Z")

    def test_parse_date(self):
        self.assertEqual(parse_date("2026-03-04"), date(2026, 3, 4))

    def test_month_key(self):
        self.assertEqual(month_key(datetime(2026, 3, 31, 12, tzinfo=timezone.utc)), "2026-03")

    def test_business_days_skip_weekend(self):
        self.assertEqual(add_business_days(date(2026, 3, 6), 1), date(2026, 3, 9))
        self.assertEqual(add_business_days(date(2026, 3, 2), 5), date(2026, 3, 9))

    def test_days_between(self):
        a = datetime(2026, 1, 1, tzinfo=timezone.utc)
        b = datetime(2026, 1, 11, 5, tzinfo=timezone.utc)
        self.assertEqual(days_between(a, b), 10)
        self.assertEqual(days_between(b, a), 10)
