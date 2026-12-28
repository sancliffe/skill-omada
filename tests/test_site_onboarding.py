import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from site_onboarding import assess_readiness, build_onboarding_plan, fixture_site_input  # noqa: E402


class TestSiteOnboarding(unittest.TestCase):
    def test_detects_dhcp_and_backup_gaps(self):
        data = fixture_site_input("Branch-01")
        gaps = assess_readiness(data)
        ids = {g["id"] for g in gaps}
        self.assertIn("ONB-DHCP-01", ids)
        self.assertIn("ONB-BACKUP-01", ids)

    def test_onboard_plan_includes_dry_run_and_diff(self):
        data = fixture_site_input("Branch-01")
        plan = build_onboarding_plan("Branch-01", data, "onboard")
        phases = [p["phase"] for p in plan]
        self.assertIn("dry-run-adoption", phases)
        self.assertIn("verification", phases)


if __name__ == "__main__":
    unittest.main()
