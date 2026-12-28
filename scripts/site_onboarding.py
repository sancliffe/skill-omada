#!/usr/bin/env python3
"""Discover Omada site readiness or generate a dry-run onboarding plan."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _redact import redact_obj  # noqa: E402

def fixture_site_input(site: str) -> dict[str, Any]:
    return {
        "site": site,
        "controller_reachable": True,
        "ntp_synced": True,
        "management_vlan": 10,
        "wan_count": 2,
        "switch_count": 1,
        "ap_count": 2,
        "poe_allocated_w": 82.0,
        "poe_budget_w": 120.0,
        "dhcp_scopes": [{"vlan": 10, "utilization_pct": 42.0}, {"vlan": 20, "utilization_pct": 88.0}],
        "backup_enabled": False,
        "vlans": [10, 20, 30],
    }


def assess_readiness(data: dict[str, Any]) -> list[dict[str, Any]]:
    gaps: list[dict[str, Any]] = []
    if "controller_reachable" in data and not data["controller_reachable"]:
        gaps.append({
            "id": "ONB-CTRL-01",
            "severity": "high",
            "detail": "Controller is not reachable from management subnet",
            "remediation": "Verify Inform URL, firewall ports, and TLS/DNS resolution before adoption.",
        })
    if "ntp_synced" in data and not data["ntp_synced"]:
        gaps.append({
            "id": "ONB-NTP-01",
            "severity": "medium",
            "detail": "Controller or device NTP clock sync is not confirmed",
            "remediation": "Configure NTP servers so certificates, logs, and schedules remain accurate.",
        })
    if "management_vlan" in data and not data["management_vlan"]:
        gaps.append({
            "id": "ONB-VLAN-01",
            "severity": "medium",
            "detail": "Dedicated management VLAN is not specified",
            "remediation": "Assign an isolated management VLAN and verify trunk native/tagged rules.",
        })
    budget = float(data.get("poe_budget_w") or 0.0)
    allocated = float(data.get("poe_allocated_w") or 0.0)
    if budget > 0 and (allocated / budget) >= 0.85:
        gaps.append({
            "id": "ONB-POE-01",
            "severity": "high",
            "detail": f"PoE utilization is high ({allocated:.1f}W / {budget:.1f}W)",
            "remediation": "Confirm headroom before adopting additional PoE APs or cameras.",
        })
    for scope in data.get("dhcp_scopes", []):
        if float(scope.get("utilization_pct") or 0.0) >= 85.0:
            gaps.append({
                "id": "ONB-DHCP-01",
                "severity": "medium",
                "detail": f"DHCP VLAN {scope.get('vlan')} utilization is {scope.get('utilization_pct')}%",
                "remediation": "Expand pool or review lease times prior to onboarding new clients.",
            })
    if "backup_enabled" in data and not data["backup_enabled"]:
        gaps.append({
            "id": "ONB-BACKUP-01",
            "severity": "low",
            "detail": "Automated controller backup is not enabled",
            "remediation": "Enable scheduled backups before mutating site configuration.",
        })
    return gaps


def build_onboarding_plan(site: str, data: dict[str, Any], mode: str) -> list[dict[str, Any]]:
    vlans = data.get("vlans") or [10]
    plan = [
        {
            "step": 1,
            "phase": "preflight",
            "action": f"Verify controller reachability, NTP sync, and DNS for site '{site}'",
            "reversible": True,
        },
        {
            "step": 2,
            "phase": "topology",
            "action": f"Validate VLAN definitions ({vlans}) and switch trunk allowlists",
            "reversible": True,
        },
        {
            "step": 3,
            "phase": "power",
            "action": "Confirm PoE budget headroom and cable link speed before device adoption",
            "reversible": True,
        },
    ]
    if mode == "onboard":
        plan.extend([
            {
                "step": 4,
                "phase": "dry-run-adoption",
                "action": "Stage site profile and device MAC allowlist (requires explicit approval to apply)",
                "reversible": True,
            },
            {
                "step": 5,
                "phase": "verification",
                "action": "Capture post-onboarding diagnostic bundle and diff against baseline",
                "reversible": True,
            },
        ])
    return plan


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Omada site discovery and onboarding planner")
    parser.add_argument("--site", default="Default", help="Target Omada site name")
    parser.add_argument("--mode", choices=["discover", "onboard"], default="discover")
    parser.add_argument("--input", type=Path, help="Optional JSON site snapshot")
    parser.add_argument("--fixture", action="store_true", help="Use deterministic sample site data")
    parser.add_argument("--out", type=Path, help="Optional output JSON path")
    args = parser.parse_args(argv)

    if not args.input and not args.fixture:
        print("Provide --input <snapshot.json>, or --fixture for sample data. No data was generated.", file=sys.stderr)
        return 2
    raw = json.loads(args.input.read_text(encoding="utf-8")) if args.input else fixture_site_input(args.site)
    sanitized = redact_obj(raw)
    budget = float(sanitized.get("poe_budget_w") or 0.0)
    allocated = float(sanitized.get("poe_allocated_w") or 0.0)

    payload = {
        "schema_version": "1.0.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "site": args.site,
        "mode": args.mode,
        "data_source": "file" if args.input else "fixture",
        "not_checked": sorted(set(fixture_site_input(args.site)) - set(sanitized)),
        "read_only": True,
        "profile": {
            "controller_reachable": sanitized.get("controller_reachable"),
            "ntp_synced": sanitized.get("ntp_synced"),
            "management_vlan": sanitized.get("management_vlan"),
            "wan_count": sanitized.get("wan_count"),
            "switch_count": sanitized.get("switch_count"),
            "ap_count": sanitized.get("ap_count"),
            "poe_headroom_w": round(max(0.0, budget - allocated), 2) if budget and "poe_allocated_w" in sanitized else None,
            "backup_enabled": sanitized.get("backup_enabled"),
        },
        "readiness_gaps": assess_readiness(sanitized),
        "onboarding_plan": build_onboarding_plan(args.site, sanitized, args.mode),
    }

    encoded = json.dumps(payload, indent=2)
    if args.out:
        args.out.write_text(encoded + "\n", encoding="utf-8")
    else:
        print(encoded)
    return 0


if __name__ == "__main__":
    sys.exit(main())
