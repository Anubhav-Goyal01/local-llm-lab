import unittest
from decimal import Decimal

from orders.currency import UnknownCurrency, convert, format_money


class CurrencyTests(unittest.TestCase):
    def test_usd(self):
        self.assertEqual(format_money(Decimal("1234.5"), "USD"), "$1,234.50")

    def test_inr_lakh_grouping(self):
        self.assertEqual(format_money(Decimal("1234567.891"), "INR"), "₹12,34,567.89")

    def test_jpy_has_no_decimals(self):
        self.assertEqual(format_money(Decimal("1500.4"), "JPY"), "¥1,500")

    def test_negative(self):
        self.assertEqual(format_money(Decimal("-5"), "GBP"), "-£5.00")

    def test_convert(self):
        self.assertEqual(convert(Decimal("100"), "GBP", "USD"), Decimal("127.00"))
        self.assertEqual(convert(Decimal("10"), "USD", "USD"), Decimal("10"))

    def test_unknown(self):
        with self.assertRaises(UnknownCurrency):
            convert(Decimal("1"), "USD", "XYZ")
