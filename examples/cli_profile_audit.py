#!/usr/bin/env python3
"""Read-only CLI Configuration profile & GUI-conflict audit for Omada SDN (v5.9.9+)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

# Modules known to be prohibited or ineffective in Omada Controller CLI profiles (doc 13121)
PROHIBITED_MODULES = {
    "protocol vlan",
    "l2pt",
    "erps",
    "mac acl",
    "ip acl",
    "ipv6 acl",
    "ipv4 impb",
    "ipv6 impb",
    "dhcpv4 filter",
    "dhcpv6 filter",
    "dos defend",
    "reboot",
    "reset",
    "upgrade",
    "sdm profile",
}


def audit_cli_profile_text(text: str, profile_type: str = "site") -> dict[str, Any]:
    lines = text.splitlines()
    findings: list[dict[str, Any]] = []
    variables: list[str] = []

    for idx, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line or line.startswith("!"):
            continue
        if line == "#":
            continue
        if line.startswith("#"):
            findings.append({
                "line": idx,
                "severity": "warn",
                "message": "Inline '#' must be on its own line in Omada CLI profiles.",
            })
        lower = line.lower()
        for mod in PROHIBITED_MODULES:
            if mod in lower:
                findings.append({
                    "line": idx,
                    "severity": "error",
                    "message": f"Potentially prohibited or non-effective CLI module: {mod}",
                })
        if "%" in line and profile_type != "device":
            findings.append({
                "line": idx,
                "severity": "warn",
                "message": "Template variables (%var%) are only supported in Device CLI profiles.",
            })
        # Extract %var% tokens
        start = 0
        while True:
            a = line.find("%", start)
            if a == -1:
                break
            b = line.find("%", a + 1)
            if b == -1:
                break
            token = line[a + 1 : b]
            if token and token not in variables:
                variables.append(token)
            start = b + 1

    return {
        "profile_type": profile_type,
        "line_count": len(lines),
        "variables": variables,
        "finding_count": len(findings),
        "ok": not any(f["severity"] == "error" for f in findings),
        "findings": findings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Audit an Omada CLI Configuration profile file for v5.9.9+ guardrails."
    )
    parser.add_argument("profile_file", type=Path, help="Path to CLI profile text file.")
    parser.add_argument(
        "--type",
        choices=("site", "device"),
        default="site",
        help="CLI profile type (site or device).",
    )
    parser.add_argument("--json", action="store_true", help="Output report as JSON.")
    args = parser.parse_args(argv)

    if not args.profile_file.exists():
        print(f"Profile file not found: {args.profile_file}", file=sys.stderr)
        return 2

    report = audit_cli_profile_text(args.profile_file.read_text(encoding="utf-8"), args.type)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(
            f"Type: {report['profile_type']} | Lines: {report['line_count']} | "
            f"Findings: {report['finding_count']}"
        )
        for f in report["findings"]:
            print(f"  [{f['severity'].upper()}] line {f['line']}: {f['message']}")
    return 1 if any(f["severity"] == "error" for f in report["findings"]) else 0


if __name__ == "__main__":
    sys.exit(main())
