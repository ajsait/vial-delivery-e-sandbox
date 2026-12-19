import unittest
from unittest import mock

from shop.checkout import checkout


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
        self.assertEqual(result["total"], 9900 + 0 - 300)

    def test_zero_quantity_does_not_trigger_bundle(self):
        self.assertEqual(checkout([("mug", 1), ("tee", 0)])["discount"], 0)
        self.assertEqual(checkout([("mug", 0), ("tee", 1)])["discount"], 0)

    def test_carts_without_bundle_are_unchanged(self):
        cases = {
            ("mug", 1): {"items": 1200, "shipping": 495, "discount": 0, "total": 1695},
            ("tee", 3): {"items": 7500, "shipping": 0, "discount": 0, "total": 7500},
            ("poster", 2): {"items": 2000, "shipping": 495, "discount": 0, "total": 2495},
        }
        for line, expected in cases.items():
            with self.subTest(line=line):
                self.assertEqual(checkout([line]), expected)

    def test_shipping_decided_on_items_before_discount(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 1), ("poster", 2)]),
            {"items": 5700, "shipping": 0, "discount": 300, "total": 5400},
        )
        self.assertEqual(
            checkout([("mug", 1), ("tee", 1), ("mug", 1)]),
            {"items": 4900, "shipping": 495, "discount": 300, "total": 5095},
        )

    def test_discount_does_not_move_cart_below_free_shipping(self):
        # Threshold between items (3700) and items - discount (3400).
        with mock.patch("shop.checkout.FREE_SHIPPING_FROM", 3500):
            self.assertEqual(
                checkout([("mug", 1), ("tee", 1)]),
                {"items": 3700, "shipping": 0, "discount": 300, "total": 3400},
            )

    def test_accepts_one_shot_iterator(self):
        self.assertEqual(
            checkout(iter([("mug", 1), ("tee", 1)])),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )


if __name__ == "__main__":
    unittest.main()
