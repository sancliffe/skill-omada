#!/usr/bin/env python3
"""Generate dry-run, rollback-ready runbooks from correlated Omada findings."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def build_runbook(correlation_data: dict[str, Any]) -> tuple[dict[str, Any], str]:
    site = correlation_data.get("site", "Default")
    correlations = correlation_data.get("correlations", [])

    steps: list[dict[str, Any]] = []
    for idx, c in enumerate(correlations, start=1):
        steps.append({
            "step": idx,
            "correlation_id": c.get("id"),
            "priority": c.get("priority", "P2"),
            "hypothesis": c.get("hypothesis"),
            "precheck": c.get("verify_command", "Run read-only audit"),
            "mutation_requires_approval": True,
            "rollback": "Restore pre-change Omada controller backup snapshot and re-run bundle_diff.py",
        })

    if not steps:
        steps.append({
            "step": 1,
            "correlation_id": "NONE",
            "priority": "P3",
            "hypothesis": "No compound anomalies detected",
            "precheck": "python3 scripts/collect_diagnostics.py --fixture",
            "mutation_requires_approval": False,
            "rollback": "N/A (read-only)",
        })

    payload = {
        "schema_version": "1.0.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "site": site,
        "dry_run": True,
        "steps": steps,
    }

    lines = [
        f"# Omada Dry-Run Runbook — {site}",
        f"- Generated: `{payload['generated_at']}`",
        "- Mode: `dry-run` (explicit approval required before mutations)",
        "",
    ]
    for s in steps:
        lines.extend([
            f"## Step {s['step']}: {s['correlation_id']} ({s['priority']})",
            f"- Hypothesis: {s['hypothesis']}",
            f"- Precheck: `{s['precheck']}`",
            f"- Rollback: {s['rollback']}",
            "",
        ])
    return payload, "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate reversible Omada runbook")
    parser.add_argument("--input", type=Path, required=True, help="Correlated JSON path")
    parser.add_argument("--out-dir", type=Path, required=True, help="Output directory")
    args = parser.parse_args(argv)

    data = json.loads(args.input.read_text(encoding="utf-8"))
    payload, md = build_runbook(data)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "runbook.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (args.out_dir / "runbook.md").write_text(md + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
