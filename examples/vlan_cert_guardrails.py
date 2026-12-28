#!/usr/bin/env python3
"""Offline pre-flight checks for Omada VLAN IDs and certificate bundle hygiene."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def check_vlan_id(vlan_id: int) -> dict[str, Any]:
    issues: list[str] = []
    if vlan_id < 1 or vlan_id > 4094:
        issues.append("VLAN ID must be between 1 and 4094.")
    if vlan_id == 1:
        issues.append("VLAN 1 is default/native; avoid using it for isolated guest or IoT segments.")
    return {"vlan_id": vlan_id, "ok": len(issues) == 0, "issues": issues}


def check_cert_files(cert_path: Path, key_path: Path | None = None, fmt: str = "PEM") -> dict[str, Any]:
    fmt_upper = fmt.upper()
    findings: list[str] = []
    if not cert_path.exists():
        findings.append(f"Certificate file missing: {cert_path}")
    if fmt_upper == "PEM":
        if key_path is None:
            findings.append("PEM uploads require --key-file alongside the certificate chain.")
        elif not key_path.exists():
            findings.append(f"Private key file missing: {key_path}")
    elif fmt_upper in {"PFX", "PKCS12"}:
        findings.append("PFX/PKCS12 uploads should prompt for password interactively (never hardcode).")
    elif fmt_upper == "JKS":
        findings.append("Ensure JKS keystore files are gitignored before committing automation scripts.")
    else:
        findings.append(f"Unsupported or non-standard certificate format: {fmt}")
    return {
        "format": fmt_upper,
        "cert": str(cert_path),
        "key": str(key_path) if key_path else None,
        "ok": len(findings) == 0,
        "findings": findings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Offline VLAN ID & certificate pre-flight checker.")
    parser.add_argument("--vlan-id", type=int, default=None, help="VLAN ID (1-4094) to validate.")
    parser.add_argument("--cert", type=Path, default=None, help="Path to certificate/bundle file.")
    parser.add_argument("--key", type=Path, default=None, help="Path to private key (for PEM).")
    parser.add_argument("--format", default="PEM", help="Certificate format (PEM, PFX, JKS).")
    parser.add_argument("--json", action="store_true", help="Output result as JSON.")
    args = parser.parse_args(argv)

    result: dict[str, Any] = {}
    exit_code = 0
    if args.vlan_id is not None:
        vlan_res = check_vlan_id(args.vlan_id)
        result["vlan"] = vlan_res
        if not vlan_res["ok"]:
            exit_code = 1
    if args.cert is not None:
        cert_res = check_cert_files(args.cert, args.key, args.format)
        result["certificate"] = cert_res
        if not cert_res["ok"]:
            exit_code = 1
    if not result:
        parser.print_help()
        return 2

    print(json.dumps(result, indent=2))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
