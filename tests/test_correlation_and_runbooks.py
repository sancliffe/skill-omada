import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from correlate_incidents import correlate_signals, fixture_diag, fixture_drift  # noqa: E402
from runbook_generator import build_runbook  # noqa: E402


class TestCorrelationAndRunbooks(unittest.TestCase):
    def test_correlates_compound_signals(self):
        res = correlate_signals(fixture_diag(), fixture_drift())
        ids = {c["id"] for c in res["correlations"]}
        self.assertIn("CORR-PWR-01", ids)
        self.assertIn("CORR-WAN-01", ids)

    def test_runbook_is_dry_run_with_rollback(self):
        res = correlate_signals(fixture_diag(), fixture_drift())
        rb, md = build_runbook(res)
        self.assertTrue(rb["dry_run"])
        self.assertIn("Rollback:", md)


if __name__ == "__main__":
    unittest.main()
