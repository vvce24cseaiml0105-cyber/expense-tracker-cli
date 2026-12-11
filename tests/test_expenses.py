import os
import sys
import tempfile
import unittest
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from expenses import ExpenseTracker  # noqa: E402


class ExpenseTrackerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "expenses.json")
        self.t = ExpenseTracker(self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_add_assigns_ids_and_saves(self):
        a = self.t.add(120, "Food", "Lunch", on=date(2026, 1, 5))
        b = self.t.add(40.5, "travel")
        self.assertEqual((a["id"], b["id"]), (1, 2))
        self.assertEqual(a["category"], "food")
        self.assertEqual(a["date"], "2026-01-05")
        self.assertEqual(len(ExpenseTracker(self.path).list()), 2)  # persisted to disk

    def test_rejects_non_positive_amount(self):
        with self.assertRaises(ValueError):
            self.t.add(0, "food")
        with self.assertRaises(ValueError):
            self.t.add(-5, "food")

    def test_totals_and_filter(self):
        self.t.add(100, "food")
        self.t.add(50, "food")
        self.t.add(30, "travel")
        self.assertEqual(self.t.total(), 180)
        self.assertEqual(self.t.total("food"), 150)
        self.assertEqual(len(self.t.list("FOOD")), 2)
        self.assertEqual(list(self.t.by_category().items()), [("food", 150), ("travel", 30)])

    def test_delete(self):
        self.t.add(10, "misc")
        self.assertTrue(self.t.delete(1))
        self.assertFalse(self.t.delete(1))
        self.assertEqual(self.t.list(), [])

    def test_ids_never_reused_after_delete(self):
        self.t.add(10, "a")
        self.t.add(20, "b")
        self.t.delete(1)
        self.assertEqual(self.t.add(30, "c")["id"], 3)


if __name__ == "__main__":
    unittest.main()
