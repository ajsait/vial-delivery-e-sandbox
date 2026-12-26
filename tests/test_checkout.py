import unittest
from unittest.mock import patch

from shop.checkout import PRICES, checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)


if __name__ == "__main__":
    unittest.main()


class MemberTest(unittest.TestCase):
    def test_member_discount(self):
        self.assertEqual(checkout([("tee", 3)], member=True)["discount"], 1125)
        self.assertEqual(checkout([("tee", 3)], member=True)["total"], 6375)
        self.assertEqual(checkout([("tee", 3)])["discount"], 0)

    def test_member_below_threshold_pays_full_price(self):
        result = checkout([("mug", 1)], member=True)
        self.assertEqual(result["discount"], 0)
        self.assertEqual(result["total"], 1695)

    def test_member_discount_starts_at_threshold(self):
        self.assertEqual(checkout([("poster", 2)], member=True)["discount"], 300)
        with patch.dict(PRICES, {"pin": 1999}):
            self.assertEqual(checkout([("pin", 1)], member=True)["discount"], 0)

    def test_member_discount_rounds_down(self):
        with patch.dict(PRICES, {"pin": 2005}):
            self.assertEqual(checkout([("pin", 1)], member=True)["discount"], 300)
