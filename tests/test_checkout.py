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

    def test_discount_applies_from_2000_cents(self):
        r = checkout([("poster", 2)], member=True)
        self.assertEqual(r["discount"], 300)
        self.assertEqual(r["shipping"], 495)
        self.assertEqual(r["total"], 2195)

    def test_member_below_2000_cents_pays_full_price(self):
        for cart in ([("mug", 1)], [("odd", 1999)]):
            with self.subTest(cart=cart), patch.dict(PRICES, {"odd": 1}):
                self.assertEqual(checkout(cart, member=True)["discount"], 0)
                self.assertEqual(checkout(cart, member=True)["total"], checkout(cart)["total"])

    def test_discount_rounds_down_to_the_cent(self):
        with patch.dict(PRICES, {"odd": 2013}):
            self.assertEqual(checkout([("odd", 1)], member=True)["discount"], 301)
