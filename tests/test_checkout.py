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

    def test_member_discount_from_exactly_2000(self):
        r = checkout([("poster", 2)], member=True)
        self.assertEqual(r["discount"], 300)
        self.assertEqual(r["total"], 2195)

    def test_member_below_2000_pays_full_price(self):
        r = checkout([("mug", 1)], member=True)
        self.assertEqual(r["discount"], 0)
        self.assertEqual(r["total"], 1695)

    def test_member_discount_rounds_down(self):
        with mock.patch.dict(PRICES, {"odd": 2004}):
            self.assertEqual(checkout([("odd", 1)], member=True)["discount"], 300)  # 300.60 floors to 300
