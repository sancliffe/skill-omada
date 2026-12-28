"""Offline/export security, ACL, IDS/IPS, and session-timeout triage helper."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _common import emit_json


def analyze_security_export(payload: dict[str, Any]) -> dict[str, Any]:
    attack_defense = payload.get("attack_defense") or {}
    ids_ips = payload.get("ids_ips") or {}
    timeouts = payload.get("session_timeouts") or {}
    acl_hits = payload.get("acl_denies") or []

    findings: list[dict[str, str]] = []
    if attack_defense.get("flood_drops", 0) > 0:
        findings.append({
            "severity": "warning",
            "area": "attack_defense",
            "decision": "Verify flood/SYN/UDP rate thresholds against legitimate burst traffic before disabling protection.",
        })
    if ids_ips.get("blocked_count", 0) > 0 and not ids_ips.get("suppressed_signatures"):
        findings.append({
            "severity": "info",
            "area": "ids_ips",
            "decision": "Cross-check blocked source IPs against Logs > Events/Alerts and add temporary allow/suppression only after confirming false positive.",
        })
    if timeouts.get("tcp_established_sec", 0) and timeouts.get("tcp_established_sec") < 300:
        findings.append({
            "severity": "warning",
            "area": "session_timeouts",
            "decision": "Short TCP established timeout may drop idle SSH/RDP/VoIP sessions; inspect UI session timeout settings.",
        })
    if len(acl_hits) > 0:
        findings.append({
            "severity": "info",
            "area": "acl",
            "decision": "Review ACL deny matches alongside VLAN/subnet membership before broadening policy rules.",
        })

    return {
        "mode": "offline-export",
        "summary": {
            "flood_drops": attack_defense.get("flood_drops", "not checked"),
            "ids_blocked": ids_ips.get("blocked_count", "not checked"),
            "acl_deny_samples": len(acl_hits) if "acl_denies" in payload else "not checked",
        },
        "findings": findings,
        "manual_ui_checks": [
            "Security > Attack Defense",
            "Security > IDS/IPS (blocked/allowed/suppressed lists)",
            "Insights > Port Forwarding Status & VPN Status",
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analyze exported Omada security/IDS/session state (offline).")
    parser.add_argument("--input", type=pathlib.Path, help="Optional JSON export of UI security/IDS/timeout fields.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = parser.parse_args(argv)

    data: dict[str, Any] = {}
    if args.input:
        data = json.loads(args.input.read_text(encoding="utf-8"))
    report = analyze_security_export(data)
    if args.json:
        emit_json(report)
    else:
        print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
