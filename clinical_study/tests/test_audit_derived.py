"""Check that the consistency audit fails on intentionally corrupted copies."""
import json
from pathlib import Path
import sys
import unittest

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from audit_derived import RESULTS, audit_primary, audit_pairing  # noqa: E402


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pred = pd.read_parquet(RESULTS / "primary_predictions.parquet")
        cls.metrics = pd.read_csv(RESULTS / "participant_metrics.csv")
        cls.inventory = json.loads((RESULTS / "cycle_inventory.json").read_text())

    def test_duplicate_key(self):
        altered = pd.concat([self.pred, self.pred.iloc[:1]], ignore_index=True)
        with self.assertRaisesRegex(ValueError, "Duplicate prediction key"):
            audit_primary(altered, self.metrics, self.inventory)

    def test_missing_method(self):
        with self.assertRaisesRegex(ValueError, "Incomplete paired predictions"):
            audit_primary(self.pred.iloc[1:], self.metrics, self.inventory)

    def test_mismatched_reference(self):
        altered = self.pred.copy()
        altered.loc[0, "reference"] += 1
        with self.assertRaisesRegex(ValueError, "Reference differs"):
            audit_primary(altered, self.metrics, self.inventory)

    def test_corrupt_published_metric(self):
        altered = self.metrics.copy()
        row = altered.index[altered.experiment == "primary"][0]
        altered.loc[row, "rmse"] += 1
        with self.assertRaisesRegex(ValueError, "differs from published"):
            audit_primary(self.pred, altered, self.inventory)

    def test_corrupt_pairing_summary(self):
        traces = pd.read_csv(RESULTS / "physical_pairing_traces.csv")
        prior = json.loads((RESULTS / "physical_pairing.json").read_text())
        prior[0]["norm_correlation_zero_lag"] += .01
        with self.assertRaisesRegex(ValueError, "primary correlation"):
            audit_pairing(traces, prior, None, None, None)


if __name__ == "__main__":
    unittest.main(verbosity=2)
