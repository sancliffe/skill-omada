import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from drift_guard import evaluate_drift  # noqa: E402
from export_handoff_pack import build_handoff_pack  # noqa: E402


class TestDriftAndExport(unittest.TestCase):
    def test_drift_detects_critical_wan_loss(self):
        baseline = {"checks": {"wan": {"loss_pct": 0.1, "rtt_ms": 20.0}}}
        current = {"checks": {"wan": {"loss_pct": 5.5, "rtt_ms": 25.0}}}
        res = evaluate_drift(baseline, current)
        self.assertEqual(res["status"], "critical")
        self.assertEqual(res["alerts"][0]["metric"], "wan.loss_pct")

    def test_handoff_pack_redacts_secrets(self):
        pack, md = build_handoff_pack("Site-A", {"api_token": "xyz", "findings": ["OK"]})
        self.assertNotIn("xyz", str(pack))
        self.assertIn("Site-A", md)


if __name__ == "__main__":
    unittest.main()
