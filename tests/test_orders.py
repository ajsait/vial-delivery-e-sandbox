import json
import tempfile
import unittest
from pathlib import Path

from shop.checkout import checkout
from shop.orders import save_order


class SaveOrderTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "orders.jsonl"

    def test_new_file_holds_one_json_line(self):
        order = checkout([("mug", 1)])
        save_order(order, self.path)
        text = self.path.read_text(encoding="utf-8")
        self.assertEqual(text.count("\n"), 1)
        self.assertTrue(text.endswith("\n"))
        self.assertEqual(json.loads(text), order)

    def test_later_orders_are_appended_in_order(self):
        orders = [checkout([("mug", 1)]), checkout([("tee", 3)])]
        for order in orders:
            save_order(order, self.path)
        lines = self.path.read_text(encoding="utf-8").splitlines()
        self.assertEqual([json.loads(line) for line in lines], orders)


if __name__ == "__main__":
    unittest.main()
