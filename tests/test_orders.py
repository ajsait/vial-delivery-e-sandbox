import json
import os
import tempfile
import unittest

from shop.checkout import checkout
from shop.orders import save_order


class SaveOrderTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "orders.jsonl")

    def read(self):
        with open(self.path, encoding="utf-8") as file:
            return file.read()

    def test_first_order_creates_file_with_one_line(self):
        order = checkout([("mug", 1)])
        save_order(order, self.path)
        text = self.read()
        self.assertEqual(text.count("\n"), 1)
        self.assertTrue(text.endswith("\n"))
        self.assertEqual(json.loads(text), order)

    def test_next_order_is_appended_after_existing_lines(self):
        first, second = checkout([("mug", 1)]), checkout([("tee", 3)])
        save_order(first, self.path)
        before = self.read()
        save_order(second, self.path)
        after = self.read()
        self.assertTrue(after.startswith(before))
        self.assertEqual([json.loads(line) for line in after.splitlines()], [first, second])


if __name__ == "__main__":
    unittest.main()
