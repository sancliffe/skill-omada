#!/usr/bin/env python3
"""Read-only Omada SDN Controller info, SSL/target posture, and inventory audit."""

from __future__ import annotations

import asyncio
import json
import os
import sys
from typing import Any

from _common import build_arg_parser, create_site_client, env_bool, safe_attr


async def audit_controller(site_override: str | None = None, as_json: bool = False) -> int:
    ctx = create_site_client(site_override)
    if ctx is None:
        return 2
    site, client = ctx

    verify_ssl = env_bool("OMADA_VERIFY_SSL", True)
    controller_url = os.environ.get("OMADA_URL", "")

    async with client:
        devices = await client.get_devices() if hasattr(client, "get_devices") else []
        clients = await client.get_connected_clients() if hasattr(client, "get_connected_clients") else []
        ctrl_info = (
            await client.get_controller_info()
            if hasattr(client, "get_controller_info")
            else None
        )

    payload: dict[str, Any] = {
        "site": site,
        "controller_url": controller_url,
        "verify_ssl": verify_ssl,
        "device_count": len(devices or []),
        "connected_client_count": len(clients or []),
        "controller": {
            "version": safe_attr(ctrl_info, "controller_version", "version", default=None),
            "model": safe_attr(ctrl_info, "model", default=None),
            "api_version": safe_attr(ctrl_info, "api_version", default=None),
        },
    }

    if as_json:
        print(json.dumps(payload, indent=2, default=str))
    else:
        print(
            f"Site: {site} | Devices: {payload['device_count']} | "
            f"Clients: {payload['connected_client_count']} | verify_ssl={verify_ssl}"
        )
        if payload["controller"]["version"]:
            print(f"  Controller version: {payload['controller']['version']}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser("Read-only Omada SDN Controller info and inventory audit.")
    args = parser.parse_args(argv)
    return asyncio.run(audit_controller(site_override=args.site, as_json=args.json))


if __name__ == "__main__":
    sys.exit(main())
