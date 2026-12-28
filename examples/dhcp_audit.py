#!/usr/bin/env python3
"""Read-only DHCP reservation and LAN subnet audit for TP-Link Omada SDN sites."""

from __future__ import annotations

import asyncio
import json
import pathlib
import sys
from typing import Any

_EXAMPLES_DIR = pathlib.Path(__file__).resolve().parent
if str(_EXAMPLES_DIR) not in sys.path:
    sys.path.insert(0, str(_EXAMPLES_DIR))

from _common import build_arg_parser, create_site_client, safe_attr


async def audit_dhcp(site_override: str | None = None, as_json: bool = False) -> int:
    ctx = create_site_client(site_override)
    if ctx is None:
        return 2
    site, client = ctx

    async with client:
        reservations = (
            await client.get_dhcp_reservations()
            if hasattr(client, "get_dhcp_reservations")
            else []
        )
        networks = (
            await client.get_lan_networks()
            if hasattr(client, "get_lan_networks")
            else []
        )

    rows: list[dict[str, Any]] = [
        {
            "name": str(safe_attr(r, "name", "host_name", default="<unnamed>")),
            "mac": str(safe_attr(r, "mac", default="<no-mac>")),
            "ip": str(safe_attr(r, "ip", "ip_address", default="<no-ip>")),
            "network_id": safe_attr(r, "network_id", "vlan_id"),
        }
        for r in reservations
    ]

    payload = {
        "site": site,
        "lan_network_count": len(networks),
        "reservation_count": len(rows),
        "reservations": rows,
    }
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"SITE: {site} LAN_NETWORKS: {len(networks)} DHCP_RESERVATIONS: {len(rows)}")
        for row in rows:
            print(f"{row['name']}\t{row['mac']}\t{row['ip']}\tnet={row['network_id']}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser("Read-only Omada DHCP reservation audit.")
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    return asyncio.run(audit_dhcp(site_override=args.site, as_json=args.json))


if __name__ == "__main__":
    raise SystemExit(main())
