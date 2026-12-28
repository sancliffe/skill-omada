import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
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


if __name__ == "__main__":
    unittest.main()
