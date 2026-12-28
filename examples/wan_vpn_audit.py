#!/usr/bin/env python3
"""Read-only WAN, VPN, and DHCP posture audit for TP-Link Omada SDN sites."""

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


async def audit_wan_vpn(site_override: str | None = None, as_json: bool = False) -> int:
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
        wan_ports = await client.get_wan_ports() if hasattr(client, "get_wan_ports") else []
        vpn_tunnels = await client.get_vpn_list() if hasattr(client, "get_vpn_list") else []
        dhcp_leases = await client.get_dhcp_reservations() if hasattr(client, "get_dhcp_reservations") else []

    payload = {
        "site": site,
        "wan_port_count": len(wan_ports),
        "vpn_tunnel_count": len(vpn_tunnels),
        "dhcp_reservation_count": len(dhcp_leases),
    }
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        print(
            f"SITE: {site} WAN_PORTS: {payload['wan_port_count']} "
            f"VPN_TUNNELS: {payload['vpn_tunnel_count']} "
            f"DHCP_RESERVATIONS: {payload['dhcp_reservation_count']}"
        )
    return 0


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Read-only Omada WAN, VPN, and DHCP audit.")
    parser.add_argument("--json", action="store_true", help="Output audit report as JSON.")
    parser.add_argument("--site", default=None, help="Override OMADA_SITE for this run.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(sys.argv[1:] if argv is None else argv)
    return asyncio.run(audit_wan_vpn(site_override=args.site, as_json=args.json))


if __name__ == "__main__":
    raise SystemExit(main())
