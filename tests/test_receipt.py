import unittest

from shop.receipt import receipt


class ReceiptTest(unittest.TestCase):
    def test_member_receipt(self):
        self.assertIn("Member discount (15%): -1125", receipt([("tee", 3)], member=True))

    def test_non_member_receipt_has_no_discount_line(self):
        self.assertNotIn("Member discount", receipt([("tee", 3)]))
