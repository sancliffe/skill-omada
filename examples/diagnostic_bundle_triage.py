"""Example: Render a concise markdown triage report from a diagnostic bundle."""

from __future__ import annotations

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from collect_diagnostics import build_fixture_telemetry, evaluate_telemetry, redact_obj  # noqa: E402


def render_report(bundle: dict) -> str:
    lines = [
        f"# Omada Triage Report - Site: {bundle.get('site', 'Default')}",
        f"- Symptom: `{bundle.get('symptom', 'general')}`",
        f"- Mode: `{bundle.get('mode', 'unknown')}`",
        "",
        "## Ranked Findings",
    ]
    findings = bundle.get("findings", [])
    if not findings:
        lines.append("- No anomalies exceeded thresholds.")
    for item in findings:
        lines.append(
            f"- **[{item['severity'].upper()}] {item['id']} ({item['confidence']:.0%})**: "
            f"{item['title']} — {item['evidence']}. Action: {item['recommended_action']}"
        )
    return "\n".join(lines)


if __name__ == "__main__":
    telemetry = redact_obj(build_fixture_telemetry("Default"))
    bundle = {
        "site": "Default",
        "symptom": "wan_loss",
        "mode": "fixture",
        "findings": evaluate_telemetry(telemetry, "wan_loss"),
    }
    print(render_report(bundle))
    _ = json.dumps(bundle)
