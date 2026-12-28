#!/usr/bin/env python3
"""Read-only VLAN and network inventory audit for TP-Link Omada SDN sites."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from typing import Any

from tplink_omada_client import OmadaSiteClient


def _env_bool(name: str, default: bool = True) -> bool:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _vlan_row(vlan: Any) -> dict[str, Any]:
    return {
        "vlan_id": getattr(vlan, "vlan_id", None) or getattr(vlan, "vid", None),
        "name": str(getattr(vlan, "name", None) or "<unnamed>"),
        "purpose": str(getattr(vlan, "purpose", None) or getattr(vlan, "application", None) or "<unknown>"),
        "subnet": getattr(vlan, "subnet", None) or getattr(vlan, "gateway_ip", None),
    }


async def audit_vlans(site_override: str | None = None, as_json: bool = False) -> int:
    missing = [k for k in ("OMADA_URL", "OMADA_USERNAME", "OMADA_PASSWORD") if not os.environ.get(k)]
    if missing:
        print(f"Missing required environment variables: {', '.join(missing)}", file=sys.stderr)
        return 2

    url = os.environ["OMADA_URL"].strip()
    username = os.environ["OMADA_USERNAME"]
    password = os.environ["OMADA_PASSWORD"]
    site = (site_override or os.environ.get("OMADA_SITE") or "Default").strip() or "Default"
    verify_ssl = _env_bool("OMADA_VERIFY_SSL", default=True)

    async with OmadaSiteClient(
        url=url,
        username=username,
        password=password,
        site=site,
        verify_ssl=verify_ssl,
    ) as client:
        vlans = await client.get_vlans() if hasattr(client, "get_vlans") else []
        networks = await client.get_lan_networks() if hasattr(client, "get_lan_networks") else []

    vlan_rows = [_vlan_row(v) for v in vlans]
    payload = {
        "site": site,
        "vlan_count": len(vlan_rows),
        "lan_network_count": len(networks),
        "vlans": vlan_rows,
    }
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"SITE: {site} (vlans: {len(vlan_rows)}, lan_networks: {len(networks)})")
        for row in vlan_rows:
            print(f"VLAN {row['vlan_id']}\t{row['name']}\tpurpose={row['purpose']}\tsubnet={row['subnet']}")
    return 0


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Read-only Omada VLAN and LAN network audit.")
    parser.add_argument("--json", action="store_true", help="Output audit report as JSON.")
    parser.add_argument("--site", default=None, help="Override OMADA_SITE for this run.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(sys.argv[1:] if argv is None else argv)
    return asyncio.run(audit_vlans(site_override=args.site, as_json=args.json))


if __name__ == "__main__":
    raise SystemExit(main())
