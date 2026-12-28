#!/usr/bin/env python3
"""Collect, sanitize, and score Omada diagnostic evidence for decision-making."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SENSITIVE_KEYS = {
    "password",
    "secret",
    "token",
    "cookie",
    "psk",
    "key",
    "authorization",
    "api_key",
}


def redact_obj(value: Any) -> Any:
    if isinstance(value, dict):
        cleaned: dict[str, Any] = {}
        for k, v in value.items():
            if any(s in k.lower() for s in SENSITIVE_KEYS):
                cleaned[k] = "[REDACTED]"
            else:
                cleaned[k] = redact_obj(v)
        return cleaned
    if isinstance(value, list):
        return [redact_obj(item) for item in value]
    if isinstance(value, str):
        return re.sub(r"(Bearer\s+)[A-Za-z0-9._-]+", r"\1[REDACTED]", value)
    return value


def build_fixture_telemetry(site: str) -> dict[str, Any]:
    return {
        "site": site,
        "wan": {
            "primary_up": True,
            "loss_pct": 4.2,
            "rtt_ms": 88.0,
            "failover_active": False,
        },
        "switching": {
            "poe_allocated_w": 112.0,
            "poe_budget_w": 120.0,
            "port_errors": 14,
            "mesh_isolated_aps": 0,
        },
        "wireless": {
            "avg_retry_pct": 18.5,
            "low_rssi_clients": 3,
            "channel_util_pct": 74.0,
        },
        "dhcp": {
            "pool_utilization_pct": 86.0,
            "conflicts": 1,
        },
    }


def evaluate_telemetry(telemetry: dict[str, Any], symptom: str) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []

    wan = telemetry.get("wan", {})
    if wan.get("loss_pct", 0) >= 2.0 or not wan.get("primary_up", True):
        findings.append({
            "id": "WAN-001",
            "severity": "high",
            "confidence": 0.85 if symptom == "wan_loss" else 0.70,
            "title": "WAN packet loss or link instability detected",
            "evidence": f"primary_up={wan.get('primary_up')}, loss_pct={wan.get('loss_pct')}, rtt_ms={wan.get('rtt_ms')}",
            "recommended_action": "Run MTR/packet capture on WAN edge and verify ISP/failover thresholds.",
        })

    sw = telemetry.get("switching", {})
    budget = sw.get("poe_budget_w") or 0
    allocated = sw.get("poe_allocated_w") or 0
    if budget > 0 and (allocated / budget) >= 0.90:
        findings.append({
            "id": "POE-001",
            "severity": "high",
            "confidence": 0.88 if symptom == "poe_overload" else 0.75,
            "title": "Switch PoE budget near or at capacity",
            "evidence": f"poe_allocated_w={allocated}, poe_budget_w={budget}",
            "recommended_action": "Audit non-critical PoE loads and stagger AP/camera power profiles.",
        })
    if sw.get("port_errors", 0) > 0:
        findings.append({
            "id": "SW-002",
            "severity": "medium",
            "confidence": 0.72,
            "title": "Switch port errors present",
            "evidence": f"port_errors={sw.get('port_errors')}",
            "recommended_action": "Inspect cabling, SFP optics, and duplex/speed negotiation on affected ports.",
        })

    wl = telemetry.get("wireless", {})
    if wl.get("avg_retry_pct", 0) >= 15.0 or wl.get("channel_util_pct", 0) >= 75.0:
        findings.append({
            "id": "WIFI-001",
            "severity": "medium",
            "confidence": 0.82 if symptom == "roaming_drop" else 0.68,
            "title": "Elevated wireless retries or airtime utilization",
            "evidence": f"avg_retry_pct={wl.get('avg_retry_pct')}, channel_util_pct={wl.get('channel_util_pct')}",
            "recommended_action": "Check co-channel interference, TX power overlap, and client RSSI distribution.",
        })

    dhcp = telemetry.get("dhcp", {})
    if dhcp.get("pool_utilization_pct", 0) >= 85.0:
        findings.append({
            "id": "DHCP-001",
            "severity": "medium",
            "confidence": 0.78 if symptom == "dhcp_exhaustion" else 0.65,
            "title": "DHCP pool utilization is high",
            "evidence": f"pool_utilization_pct={dhcp.get('pool_utilization_pct')}, conflicts={dhcp.get('conflicts', 0)}",
            "recommended_action": "Review lease durations, guest VLAN isolation, and IP scope sizing.",
        })

    findings.sort(key=lambda f: f["confidence"], reverse=True)
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Omada diagnostic evidence collector")
    parser.add_argument("--site", default="Default", help="Omada site name")
    parser.add_argument("--symptom", default="general", help="Reported incident symptom")
    parser.add_argument("--input", type=Path, help="Optional JSON telemetry file")
    parser.add_argument("--fixture", action="store_true", help="Use deterministic sample telemetry")
    parser.add_argument("--out", type=Path, help="Output JSON bundle path")
    args = parser.parse_args(argv)

    if args.input:
        raw = json.loads(args.input.read_text(encoding="utf-8"))
        mode = "file"
    else:
        raw = build_fixture_telemetry(args.site)
        mode = "fixture"

    sanitized = redact_obj(raw)
    findings = evaluate_telemetry(sanitized, args.symptom)

    bundle = {
        "schema_version": "1.0.0",
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "site": args.site,
        "symptom": args.symptom,
        "mode": mode,
        "checks": {
            "wan": sanitized.get("wan", {}),
            "switching": sanitized.get("switching", {}),
            "wireless": sanitized.get("wireless", {}),
            "dhcp": sanitized.get("dhcp", {}),
        },
        "findings": findings,
    }

    payload = json.dumps(bundle, indent=2)
    if args.out:
        args.out.write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
