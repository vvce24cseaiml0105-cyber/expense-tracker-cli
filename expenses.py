"""Expense Tracker: a simple command-line app to record and summarise spending.

Usage:
    python expenses.py add 250 food "Lunch with friends"
    python expenses.py list
    python expenses.py list --category food
    python expenses.py summary
    python expenses.py delete 3
"""
import argparse
import json
import os
import sys
from datetime import date

DEFAULT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expenses.json")


class ExpenseTracker:
    """Stores expenses in a JSON file. Each expense: id, date, amount, category, note."""

    def __init__(self, path=DEFAULT_FILE):
        self.path = path
        self.expenses = self._load()

    def _load(self):
        if not os.path.exists(self.path):
            return []
        with open(self.path, encoding="utf-8") as f:
            return json.load(f)

    def _save(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.expenses, f, indent=2)

    def add(self, amount, category, note="", on=None):
        amount = float(amount)
        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        next_id = max((e["id"] for e in self.expenses), default=0) + 1
        expense = {
            "id": next_id,
            "date": (on or date.today()).isoformat(),
            "amount": round(amount, 2),
            "category": category.strip().lower(),
            "note": note.strip(),
        }
        self.expenses.append(expense)
        self._save()
        return expense

    def delete(self, expense_id):
        before = len(self.expenses)
        self.expenses = [e for e in self.expenses if e["id"] != expense_id]
        if len(self.expenses) == before:
            return False
        self._save()
        return True

    def list(self, category=None):
        if category:
            return [e for e in self.expenses if e["category"] == category.lower()]
        return list(self.expenses)

    def total(self, category=None):
        return round(sum(e["amount"] for e in self.list(category)), 2)

    def by_category(self):
        totals = {}
        for e in self.expenses:
            totals[e["category"]] = round(totals.get(e["category"], 0) + e["amount"], 2)
        return dict(sorted(totals.items(), key=lambda kv: kv[1], reverse=True))


def print_table(expenses):
    if not expenses:
        print("No expenses yet. Add one with: python expenses.py add 100 food \"Snacks\"")
        return
    print(f"{'ID':>3}  {'Date':<10}  {'Amount':>10}  {'Category':<12}  Note")
    print("-" * 60)
    for e in expenses:
        print(f"{e['id']:>3}  {e['date']:<10}  {e['amount']:>10.2f}  {e['category']:<12}  {e['note']}")


def print_summary(tracker):
    totals = tracker.by_category()
    grand = tracker.total()
    if not totals:
        print("No expenses yet.")
        return
    print(f"{'Category':<12}  {'Total':>10}  Share")
    print("-" * 40)
    for cat, amt in totals.items():
        share = amt / grand * 100
        bar = "#" * round(share / 5)
        print(f"{cat:<12}  {amt:>10.2f}  {share:5.1f}% {bar}")
    print("-" * 40)
    print(f"{'TOTAL':<12}  {grand:>10.2f}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Track your expenses from the command line.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="add an expense")
    p_add.add_argument("amount", type=float)
    p_add.add_argument("category")
    p_add.add_argument("note", nargs="?", default="")

    p_list = sub.add_parser("list", help="list expenses")
    p_list.add_argument("--category")

    sub.add_parser("summary", help="totals per category")

    p_del = sub.add_parser("delete", help="delete an expense by id")
    p_del.add_argument("id", type=int)

    args = parser.parse_args(argv)
    tracker = ExpenseTracker()

    if args.command == "add":
        try:
            e = tracker.add(args.amount, args.category, args.note)
        except ValueError as err:
            print(f"Error: {err}")
            return 1
        print(f"Added #{e['id']}: {e['amount']:.2f} on {e['category']}")
    elif args.command == "list":
        items = tracker.list(args.category)
        print_table(items)
        if items:
            print(f"\nTotal: {tracker.total(args.category):.2f}")
    elif args.command == "summary":
        print_summary(tracker)
    elif args.command == "delete":
        print(f"Deleted #{args.id}" if tracker.delete(args.id) else f"No expense with id {args.id}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
