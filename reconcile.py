"""Reconcile two CSV exports by transaction ID and amount."""
import argparse
import csv
import re
import sys
from pathlib import Path


def read_export(path):
    with path.open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != ["transaction_id", "amount"]:
            raise ValueError(f"{path}: expected transaction_id,amount")
        amounts = {}
        for row in reader:
            transaction_id = (row["transaction_id"] or "").strip()
            amount = row["amount"] or ""
            if None in row or not transaction_id:
                raise ValueError(f"{path}:{reader.line_num}: malformed row")
            if transaction_id in amounts:
                raise ValueError(f"{path}:{reader.line_num}: duplicate ID {transaction_id}")
            if not re.fullmatch(r"-?[0-9]{1,12}\.[0-9]{2}", amount):
                raise ValueError(f"{path}:{reader.line_num}: expected a two-decimal amount")
            amounts[transaction_id] = int(amount.replace(".", ""))
        return amounts


def reconcile(ledger, statement):
    for transaction_id in sorted(ledger.keys() | statement.keys()):
        if transaction_id not in statement:
            yield transaction_id, "missing_from_statement"
        elif transaction_id not in ledger:
            yield transaction_id, "missing_from_ledger"
        elif ledger[transaction_id] != statement[transaction_id]:
            yield transaction_id, "amount_mismatch"
        else:
            yield transaction_id, "matched"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("statement", type=Path)
    args = parser.parse_args()
    try:
        ledger = read_export(args.ledger)
        statement = read_export(args.statement)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    writer = csv.writer(sys.stdout)
    writer.writerow(("transaction_id", "status"))
    writer.writerows(reconcile(ledger, statement))


if __name__ == "__main__":
    main()
