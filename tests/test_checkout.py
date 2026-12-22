import unittest
from unittest import mock

from shop import checkout as checkout_module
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
        self.assertEqual(
            checkout([("mug", 2), ("tee", 2)]),
            {"items": 7400, "shipping": 0, "discount": 300, "total": 7100},
        )

    def test_discount_applies_once_with_repeated_lines(self):
        result = checkout([("mug", 1), ("tee", 1), ("mug", 1), ("tee", 1)])
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["total"], 7100)

    def test_one_shot_iterable_cart_gets_discount(self):
        self.assertEqual(
            checkout(iter([("mug", 1), ("tee", 1)])),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_zero_quantity_does_not_qualify(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 0)]),
            {"items": 1200, "shipping": 495, "discount": 0, "total": 1695},
        )
        self.assertEqual(checkout([("mug", 0), ("tee", 1)])["discount"], 0)

    def test_carts_without_bundle_unchanged(self):
        cases = {
            (("mug", 1),): (1200, 495),
            (("tee", 3),): (7500, 0),
            (("poster", 2),): (2000, 495),
            (("mug", 2), ("poster", 3)): (5400, 0),
            (): (0, 495),
        }
        for cart, (items, shipping) in cases.items():
            with self.subTest(cart=cart):
                self.assertEqual(
                    checkout(list(cart)),
                    {
                        "items": items,
                        "shipping": shipping,
                        "discount": 0,
                        "total": items + shipping,
                    },
                )

    def test_shipping_decided_on_items_before_discount(self):
        # 5900 is above the threshold, 5900 - 300 = 5600 is not.
        with mock.patch.object(checkout_module, "FREE_SHIPPING_FROM", 5800):
            result = checkout([("mug", 2), ("tee", 1), ("poster", 1)])
        self.assertEqual(
            result,
            {"items": 5900, "shipping": 0, "discount": 300, "total": 5600},
        )


if __name__ == "__main__":
    unittest.main()
