import unittest
from unittest.mock import patch

from shop.checkout import PRICES, checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)


class BundleDiscountTest(unittest.TestCase):
    def test_mug_and_tee_get_discount(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 1)]),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_discount_applies_once_per_cart(self):
        result = checkout([("mug", 2), ("tee", 3)])
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["total"], 2400 + 7500 - 300)

    def test_carts_without_bundle_are_unchanged(self):
        cases = {
            "mug only": ([("mug", 1)], 1200, 495),
            "tee only": ([("tee", 3)], 7500, 0),
            "poster only": ([("poster", 2)], 2000, 495),
            "mug and poster": ([("mug", 1), ("poster", 1)], 2200, 495),
        }
        for name, (cart, items, shipping) in cases.items():
            with self.subTest(name):
                self.assertEqual(
                    checkout(cart),
                    {"items": items, "shipping": shipping, "discount": 0,
                     "total": items + shipping},
                )

    def test_bundle_detected_in_one_shot_iterable(self):
        self.assertEqual(checkout(iter([("mug", 1), ("tee", 1)]))["discount"], 300)
        lines = map(iter, [("mug", 1), ("tee", 1)])
        self.assertEqual(checkout(lines)["discount"], 300)

    def test_zero_quantity_line_does_not_qualify(self):
        self.assertEqual(checkout([("mug", 0), ("tee", 1)])["discount"], 0)
        self.assertEqual(checkout([("mug", 1), ("tee", 0)])["discount"], 0)

    def test_shipping_decided_on_items_before_discount(self):
        # No cart at today's prices lands in (5000, 5300], so adjust one price:
        # items 5100 > 5000 ships free, though items - discount = 4800.
        with patch.dict(PRICES, {"poster": 1400}):
            result = checkout([("mug", 1), ("tee", 1), ("poster", 1)])
        self.assertEqual(result["items"], 5100)
        self.assertEqual(result["shipping"], 0)
        self.assertEqual(result["total"], 4800)


if __name__ == "__main__":
    unittest.main()
