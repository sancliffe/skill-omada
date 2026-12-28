#!/usr/bin/env python3
"""Read-only AP and wireless radio inventory audit for TP-Link Omada SDN sites."""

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


def _ap_row(device: Any) -> dict[str, Any]:
    return {
        "name": str(safe_attr(device, "name", "device_name", default="<unnamed>")),
        "model": str(safe_attr(device, "model", default="<unknown>")),
        "mac": str(safe_attr(device, "mac", default="<no-mac>")),
        "ip": str(safe_attr(device, "ip", default="<no-ip>")),
        "status": str(safe_attr(device, "status", default="<unknown>")),
        "channel_2g": safe_attr(device, "channel_2g", "radio_2g_channel"),
        "channel_5g": safe_attr(device, "channel_5g", "radio_5g_channel"),
    }


async def audit_ap_radios(site_override: str | None = None, as_json: bool = False) -> int:
    ctx = create_site_client(site_override)
    if ctx is None:
        return 2
    site, client = ctx

    async with client:
        devices = await client.get_devices()

    aps = [
        _ap_row(d)
        for d in devices
        if str(safe_attr(d, "type", default="")).lower() in {"ap", "eap"}
        or str(safe_attr(d, "model", default="")).upper().startswith("EAP")
    ]

    payload = {
        "site": site,
        "total_devices": len(devices),
        "ap_count": len(aps),
        "aps": aps,
    }
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"SITE: {site} APS: {len(aps)}/{len(devices)}")
        for row in aps:
            print(
                f"{row['name']}\t{row['model']}\t{row['mac']}\t"
                f"2g={row['channel_2g']}\t5g={row['channel_5g']}"
            )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser("Read-only Omada AP and radio inventory audit.")
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    return asyncio.run(audit_ap_radios(site_override=args.site, as_json=args.json))


if __name__ == "__main__":
    raise SystemExit(main())
