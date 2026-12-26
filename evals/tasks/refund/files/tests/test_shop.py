import unittest

from shop.invoices import describe
from shop.payouts import seller_payouts
from shop.refunds import refund_lines


class Shop(unittest.TestCase):
    def test_even_refund(self):
        self.assertEqual(refund_lines({"items": ["a", "b"]}, 1000), [("a", 500), ("b", 500)])

    def test_payouts(self):
        self.assertEqual(seller_payouts(["x", "y"], 400), {"x": 200, "y": 200})

    def test_describe(self):
        self.assertEqual(describe(1200, 3), "$4.00, $4.00, $4.00")
