import unittest
from unittest import mock

from shop.checkout import checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)

    def test_bundle_takes_300_cents_off(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 1)]),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_bundle_discount_applies_once_per_cart(self):
        self.assertEqual(
            checkout([("mug", 2), ("tee", 2), ("mug", 1), ("tee", 1)]),
            {"items": 11100, "shipping": 0, "discount": 300, "total": 10800},
        )

    def test_carts_without_bundle_are_unchanged(self):
        cases = [
            ([], 0, 495),
            ([("mug", 2)], 2400, 495),
            ([("tee", 1), ("poster", 1)], 3500, 495),
            ([("mug", 0), ("tee", 1)], 2500, 495),
            ([("mug", 1), ("tee", 0)], 1200, 495),
            ([("tee", 2)], 5000, 495),
        ]
        for cart, items, shipping in cases:
            with self.subTest(cart=cart):
                self.assertEqual(
                    checkout(cart),
                    {
                        "items": items,
                        "shipping": shipping,
                        "discount": 0,
                        "total": items + shipping,
                    },
                )

    def test_shipping_is_decided_before_the_discount(self):
        # 3700 is above the lowered threshold, 3400 after the discount is not.
        with mock.patch("shop.checkout.FREE_SHIPPING_FROM", 3500):
            self.assertEqual(
                checkout([("mug", 1), ("tee", 1)]),
                {"items": 3700, "shipping": 0, "discount": 300, "total": 3400},
            )

    def test_cart_can_be_an_iterator(self):
        self.assertEqual(checkout(iter([("mug", 1), ("tee", 1)]))["discount"], 300)


if __name__ == "__main__":
    unittest.main()
