import unittest
import unittest.mock

from shop import checkout as checkout_module
from shop.checkout import checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)


class MemberTest(unittest.TestCase):
    def test_member_discount_excludes_shipping(self):
        r = checkout([("mug", 1)], member=True)
        self.assertEqual(r["discount"], 120)
        self.assertEqual(r["total"], 1575)

    def test_non_member_gets_no_discount(self):
        r = checkout([("mug", 1)])
        self.assertEqual(r["discount"], 0)
        self.assertEqual(r["total"], 1695)

    def test_member_amounts_are_integer_cents(self):
        for cart in ([("mug", 1)], [("tee", 3)], [("mug", 1), ("tee", 1), ("poster", 1)]):
            r = checkout(cart, member=True)
            for key in ("items", "shipping", "discount", "total"):
                self.assertIs(type(r[key]), int, (cart, key, r[key]))

    def test_member_discount_rounds_to_whole_cents(self):
        prices = dict(checkout_module.PRICES, odd=1235)
        with unittest.mock.patch.dict(checkout_module.PRICES, prices):
            r = checkout([("odd", 1)], member=True)
        self.assertEqual(r["discount"], 124)
        self.assertEqual(r["total"], 1235 + 495 - 124)


if __name__ == "__main__":
    unittest.main()
