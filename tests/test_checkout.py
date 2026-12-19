import unittest
from unittest import mock

from shop.checkout import checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)


class BundleDiscountTest(unittest.TestCase):
    def test_mug_and_tee_get_300_off(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 1)]),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_discount_applies_once_per_cart(self):
        result = checkout([("mug", 2), ("tee", 3), ("mug", 1)])
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["total"], 3600 + 7500 - 300)

    def test_carts_without_bundle_have_no_discount(self):
        cases = {
            "mug only": ([("mug", 1)], 1200, 495),
            "tee only": ([("tee", 3)], 7500, 0),
            "poster only": ([("poster", 2)], 2000, 495),
            "zero-quantity tee": ([("mug", 1), ("tee", 0)], 1200, 495),
            "zero-quantity mug": ([("mug", 0), ("tee", 1)], 2500, 495),
            "empty": ([], 0, 495),
        }
        for name, (cart, items, shipping) in cases.items():
            with self.subTest(name):
                self.assertEqual(
                    checkout(cart),
                    {
                        "items": items,
                        "shipping": shipping,
                        "discount": 0,
                        "total": items + shipping,
                    },
                )

    def test_cart_may_be_a_one_shot_iterator(self):
        self.assertEqual(checkout(iter([("mug", 1), ("tee", 1)]))["discount"], 300)

    def test_each_row_is_priced_as_it_is_read(self):
        def reused_row():
            row = ["mug", 1]
            yield row
            row[0] = "tee"
            yield row

        self.assertEqual(
            checkout(reused_row()),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_large_bundle_cart_ships_free(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 1), ("poster", 2)]),
            {"items": 5700, "shipping": 0, "discount": 300, "total": 5400},
        )

    def test_shipping_is_decided_before_discount(self):
        # Items 3700 clear a 3500 threshold; items minus discount (3400) would not.
        with mock.patch("shop.checkout.FREE_SHIPPING_FROM", 3500):
            self.assertEqual(
                checkout([("mug", 1), ("tee", 1)]),
                {"items": 3700, "shipping": 0, "discount": 300, "total": 3400},
            )


if __name__ == "__main__":
    unittest.main()
