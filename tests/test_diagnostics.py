import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from bundle_diff import diff_bundles  # noqa: E402
from collect_diagnostics import build_fixture_telemetry, evaluate_telemetry, redact_obj  # noqa: E402


class TestDiagnostics(unittest.TestCase):
    def test_redaction_strips_secrets(self):
        payload = {"api_token": "secret-123", "nested": {"wifi_psk": "hunter2"}, "site": "Lab"}
        cleaned = redact_obj(payload)
        self.assertEqual(cleaned["api_token"], "[REDACTED]")
        self.assertEqual(cleaned["nested"]["wifi_psk"], "[REDACTED]")
        self.assertEqual(cleaned["site"], "Lab")

    def test_evaluate_ranks_symptom_higher(self):
        telemetry = build_fixture_telemetry("Default")
        findings = evaluate_telemetry(telemetry, "wan_loss")
        self.assertTrue(len(findings) >= 2)
        self.assertEqual(findings[0]["id"], "WAN-001")

    def test_bundle_diff_tracks_deltas_and_findings(self):
        before = {
            "site": "Default",
            "checks": {"wan": {"loss_pct": 4.2, "rtt_ms": 88.0}},
            "findings": [{"id": "WAN-001"}, {"id": "DHCP-001"}],
        }
        after = {
            "site": "Default",
            "checks": {"wan": {"loss_pct": 0.4, "rtt_ms": 22.0}},
            "findings": [{"id": "DHCP-001"}],
        }
        diff = diff_bundles(before, after)
        self.assertEqual(diff["resolved_findings"], ["WAN-001"])
        self.assertEqual(diff["persistent_findings"], ["DHCP-001"])
        self.assertEqual(diff["metric_deltas"]["wan.loss_pct"]["delta"], -3.8)


if __name__ == "__main__":
    unittest.main()
