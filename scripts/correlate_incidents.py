#!/usr/bin/env python3
"""Correlate Omada diagnostic findings and drift alerts into compound hypotheses."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def correlate_signals(diag: dict[str, Any], drift: dict[str, Any] | None = None) -> dict[str, Any]:
    findings = diag.get("findings", [])
    finding_ids = {f.get("id") for f in findings if f.get("id")}
    alerts = (drift or {}).get("alerts", [])
    alert_metrics = {a.get("metric") for a in alerts if a.get("metric")}

    correlations: list[dict[str, Any]] = []

    if "POE-001" in finding_ids and ("WIFI-001" in finding_ids or "SW-002" in finding_ids):
        correlations.append({
            "id": "CORR-PWR-01",
            "priority": "P1",
            "confidence": 0.90,
            "hypothesis": "Switch PoE headroom stress is contributing to port errors or wireless instability",
            "signals": sorted(finding_ids & {"POE-001", "WIFI-001", "SW-002"}),
            "verify_command": "python3 examples/poe_budget_audit.py && python3 examples/switch_port_audit.py",
        })

    if "WAN-001" in finding_ids and "wan.loss_pct" in alert_metrics:
        correlations.append({
            "id": "CORR-WAN-01",
            "priority": "P1",
            "confidence": 0.92,
            "hypothesis": "Confirmed WAN packet loss breach above baseline drift threshold",
            "signals": ["WAN-001", "drift:wan.loss_pct"],
            "verify_command": "python3 examples/wan_loss_triage.py && python3 examples/wan_failover_audit.py",
        })

    if "DHCP-001" in finding_ids and "WIFI-001" in finding_ids:
        correlations.append({
            "id": "CORR-IP-01",
            "priority": "P2",
            "confidence": 0.80,
            "hypothesis": "DHCP pool pressure coinciding with elevated wireless retries/roaming friction",
            "signals": ["DHCP-001", "WIFI-001"],
            "verify_command": "python3 examples/dhcp_pool_audit.py && python3 examples/roaming_drop_triage.py",
        })

    correlations.sort(key=lambda c: (c["priority"], -c["confidence"]))

    return {
        "schema_version": "1.0.0",
        "correlated_at": datetime.now(timezone.utc).isoformat(),
        "site": diag.get("site", "Default"),
        "finding_count": len(findings),
        "alert_count": len(alerts),
        "correlations": correlations,
    }


def fixture_diag() -> dict[str, Any]:
    return {
        "site": "Default",
        "findings": [
            {"id": "POE-001", "severity": "high", "confidence": 0.88},
            {"id": "WIFI-001", "severity": "medium", "confidence": 0.82},
            {"id": "DHCP-001", "severity": "medium", "confidence": 0.78},
            {"id": "WAN-001", "severity": "high", "confidence": 0.85},
        ],
    }


def fixture_drift() -> dict[str, Any]:
    return {
        "status": "critical",
        "alerts": [{"metric": "wan.loss_pct", "severity": "critical"}],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Correlate Omada diagnostic and drift signals")
    parser.add_argument("--input", type=Path, help="Diagnostic bundle JSON")
    parser.add_argument("--drift", type=Path, help="Drift guard JSON")
    parser.add_argument("--fixture", action="store_true", help="Use sample correlated signals")
    parser.add_argument("--out", type=Path, help="Output JSON path")
    args = parser.parse_args(argv)

    if args.input:
        diag = json.loads(args.input.read_text(encoding="utf-8"))
        drift = json.loads(args.drift.read_text(encoding="utf-8")) if args.drift else None
    else:
        diag = fixture_diag()
        drift = fixture_drift()

    result = correlate_signals(diag, drift)
    encoded = json.dumps(result, indent=2)
    if args.out:
        args.out.write_text(encoded + "\n", encoding="utf-8")
    else:
        print(encoded)
    return 0


if __name__ == "__main__":
    sys.exit(main())
