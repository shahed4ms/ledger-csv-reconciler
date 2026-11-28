# Ledger CSV Reconciler

Compare a ledger export with a statement export to find missing entries and
amount discrepancies before reviewing the records manually. The demo files
contain synthetic transactions. The tool reads local files and produces a report.

Skills demonstrated include Python CLI design and CSV input validation.
Amounts are parsed as integer cents for exact comparison.

## Run locally

Use Python 3.9 or later. No third-party packages are required.

```sh
python3 reconcile.py ledger.csv statement.csv
python3 -B -m unittest -v
```

The sample ledger contains T100 at 10.00, T200 at 25.00, and T300 at -5.00.
The sample statement contains T100 at 10.00, T200 at 24.90, and T400 at 8.00.

```csv
transaction_id,status
T100,matched
T200,amount_mismatch
T300,missing_from_statement
T400,missing_from_ledger
```

## Limitations

Both exports need stable, unique transaction IDs and amounts in the same
currency with exactly two decimal places. The tool loads both files into
memory and supports one-to-one matching by ID.

## Resume bullet

- Built a Python CLI to reconcile two CSV exports by transaction ID using integer
  cents, with end-to-end tests for all four reconciliation outcomes and
  duplicate-ID rejection.
