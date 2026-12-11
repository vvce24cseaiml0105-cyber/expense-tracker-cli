# Expense Tracker (CLI)

A small command-line app in Python to record your spending and see where your money goes.
It uses only the Python standard library, so there's nothing to install.

## Usage

```bash
python expenses.py add 250 food "Lunch with friends"
python expenses.py add 60 travel "Bus pass"
python expenses.py list
python expenses.py list --category food
python expenses.py summary
python expenses.py delete 2
```

Example `summary` output:

```
Category           Total  Share
----------------------------------------
food              250.00   80.6% ################
travel             60.00   19.4% ####
----------------------------------------
TOTAL             310.00
```

Expenses are saved in `expenses.json` next to the script.

## Run the tests

```bash
python -m unittest discover tests -v
```

## Requirements

Python 3.8 or newer.
