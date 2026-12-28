#!/usr/bin/env python3
"""Read-only rogue AP and wireless radio inventory check for Omada SDN."""

from __future__ import annotations

import asyncio
import json
import sys
from typing import Any

from _common import build_arg_parser, create_site_client, safe_attr


def _rogue_row(entry: Any) -> dict[str, Any]:
    return {
        "ssid": str(safe_attr(entry, "ssid", "name", default="<hidden>")),
        "bssid": str(safe_attr(entry, "bssid", "mac", default="<no-bssid>")),
        "channel": safe_attr(entry, "channel", default=None),
        "rssi": safe_attr(entry, "rssi", "signal", default=None),
        "status": str(safe_attr(entry, "status", "type", "attack_status", default="unknown")),
    }


async def audit_rogue_aps(site_override: str | None = None, as_json: bool = False) -> int:
    ctx = create_site_client(site_override)
    if ctx is None:
        return 2
    site, client = ctx

    async with client:
        rogues = (
            await client.get_rogue_aps()
            if hasattr(client, "get_rogue_aps")
            else []
        )
        aps = (
            await client.get_access_points()
            if hasattr(client, "get_access_points")
            else []
        )

    rows = [_rogue_row(item) for item in (rogues or [])]
    payload = {
        "site": site,
        "rogue_ap_count": len(rows),
        "access_point_count": len(aps or []),
        "rogue_aps": rows,
    }

    if as_json:
        print(json.dumps(payload, indent=2, default=str))
    else:
        print(f"Site: {site} | Rogue APs: {len(rows)} | Managed APs: {len(aps or [])}")
        for row in rows:
            print(
                f"  - {row['ssid']} ({row['bssid']}) ch={row['channel']} "
                f"rssi={row['rssi']} status={row['status']}"
            )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser("Read-only rogue AP and wireless radio inventory check.")
    args = parser.parse_args(argv)
    return asyncio.run(audit_rogue_aps(site_override=args.site, as_json=args.json))


if __name__ == "__main__":
    sys.exit(main())
