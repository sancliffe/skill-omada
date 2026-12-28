"""Render a concise Markdown summary from site discovery or onboarding output."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from site_onboarding import assess_readiness, build_onboarding_plan, fixture_site_input, redact_obj  # noqa: E402


def render_site_report(site: str = "Branch-01", mode: str = "onboard") -> str:
    data = redact_obj(fixture_site_input(site))
    gaps = assess_readiness(data)
    plan = build_onboarding_plan(site, data, mode)
    lines = [
        f"# Omada Site {mode.title()} Report: {site} (SAMPLE DATA)",
        f"- Read-Only / Dry-Run: `true`",
        f"- Management VLAN: `{data.get('management_vlan')}`",
        f"- PoE Budget: `{data.get('poe_allocated_w')}W / {data.get('poe_budget_w')}W`",
        "",
        "## Readiness Gaps",
    ]
    for g in gaps:
        lines.append(f"- **[{g['severity'].upper()}] {g['id']}**: {g['detail']} — {g['remediation']}")
    lines.extend(["", "## Dry-Run Plan"])
    for step in plan:
        lines.append(f"{step['step']}. **[{step['phase']}]** {step['action']}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(render_site_report())
