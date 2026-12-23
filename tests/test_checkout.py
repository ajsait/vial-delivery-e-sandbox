import unittest
from unittest import mock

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

    def test_member_discount_applies_at_threshold(self):
        r = checkout([("poster", 2)], member=True)
        self.assertEqual((r["discount"], r["shipping"], r["total"]), (300, 495, 2195))

    def test_member_below_threshold_pays_full_price(self):
        r = checkout([("mug", 1)], member=True)
        self.assertEqual((r["discount"], r["total"]), (0, 1695))

    def test_member_discount_boundary_and_rounding(self):
        with mock.patch.dict(PRICES, {"odd": 1}):
            self.assertEqual(checkout([("odd", 1999)], member=True)["discount"], 0)
            self.assertEqual(checkout([("odd", 2001)], member=True)["discount"], 300)
            self.assertEqual(checkout([("odd", 2004)], member=True)["discount"], 300)
            self.assertEqual(checkout([("odd", 2001)])["discount"], 0)
