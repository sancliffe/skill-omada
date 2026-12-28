#!/usr/bin/env python3
"""Offline SSID & wireless segmentation hygiene checker for Omada SDN."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any


def audit_ssid_config(
    ssid: str,
    security: str,
    vlan_id: int | None = None,
    client_isolation: bool = False,
) -> dict[str, Any]:
    sec = security.strip().upper()
    findings: list[dict[str, str]] = []

    if sec in {"NONE", "OPEN"}:
        findings.append({
            "severity": "error",
            "message": "Open/unencrypted SSID detected; enable WPA2/WPA3-Personal or Enterprise.",
        })
    elif sec in {"WEP", "WPA", "TKIP"}:
        findings.append({
            "severity": "error",
            "message": f"Deprecated encryption mode ({sec}); migrate to WPA2-AES or WPA3.",
        })

    if vlan_id is None:
        findings.append({
            "severity": "warn",
            "message": "No VLAN ID specified; explicitly bind SSIDs to a dedicated VLAN.",
        })
    elif vlan_id == 1:
        findings.append({
            "severity": "warn",
            "message": "SSID bound to default VLAN 1; consider isolating guest/IoT traffic.",
        })

    if "GUEST" in ssid.upper() and not client_isolation:
        findings.append({
            "severity": "warn",
            "message": "Guest SSID does not have client isolation enabled.",
        })

    return {
        "ssid": ssid,
        "security": sec,
        "vlan_id": vlan_id,
        "client_isolation": client_isolation,
        "ok": not any(f["severity"] == "error" for f in findings),
        "findings": findings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Offline SSID security and VLAN hygiene check.")
    parser.add_argument("--ssid", required=True, help="SSID name.")
    parser.add_argument("--security", default="WPA3", help="Security mode (WPA3, WPA2, OPEN, etc.).")
    parser.add_argument("--vlan-id", type=int, default=None, help="VLAN ID (1-4094).")
    parser.add_argument("--client-isolation", action="store_true", help="Client isolation enabled.")
    parser.add_argument("--json", action="store_true", help="Output result as JSON.")
    args = parser.parse_args(argv)

    report = audit_ssid_config(args.ssid, args.security, args.vlan_id, args.client_isolation)
    print(json.dumps(report, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
