import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


class ReconcileTests(unittest.TestCase):
    def run_cli(self, ledger):
        return subprocess.run(
            [sys.executable, "reconcile.py", ledger, "statement.csv"],
            cwd=ROOT, capture_output=True, text=True,
        )

    def test_demo_reports_all_four_outcomes(self):
        result = self.run_cli("ledger.csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "transaction_id,status",
            "T100,matched",
            "T200,amount_mismatch",
            "T300,missing_from_statement",
            "T400,missing_from_ledger",
        ])

    def test_duplicate_ids_fail_without_partial_report(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "duplicate.csv"
            path.write_text("transaction_id,amount\nT100,10.00\nT100,20.00\n")
            result = self.run_cli(path)
        self.assertEqual(result.returncode, 2)
        self.assertIn("duplicate ID T100", result.stderr)
        self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
