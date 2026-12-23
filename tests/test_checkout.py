import unittest

from shop.checkout import checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)

    def test_cart_of_exactly_threshold_ships_free(self):
        # 2 tees = 5000 cents: shipping is free from 5000 cents inclusive.
        self.assertEqual(checkout([("tee", 2)])["shipping"], 0)

    def test_cart_just_below_threshold_pays_shipping(self):
        # 2 mugs + 1 tee = 4900 cents, just under the threshold.
        self.assertEqual(checkout([("mug", 2), ("tee", 1)])["shipping"], 495)


if __name__ == "__main__":
    unittest.main()
