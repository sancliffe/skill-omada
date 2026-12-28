#!/usr/bin/env python3
"""Read-only Omada site health snapshot."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    devices = await site.get_devices()
    down = [d.name for d in devices if d.status_category.name != "CONNECTED"]
    clients = len([c async for c in site.get_connected_clients()])
    networks = len(await site.get_lan_networks())
    report = {"device_count": len(devices), "not_connected_count": len(down), "not_connected_devices": down,
              "active_client_count": clients, "lan_network_count": networks,
              "status": "degraded" if down else "healthy"}
    line = f"STATUS: {report['status']} DEVICES: {len(devices)} (not connected={len(down)}) CLIENTS: {clients} LAN_NETWORKS: {networks}"
    return report, [line, *[f"NOT_CONNECTED\t{n}" for n in down]]


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser(__doc__)
    args = parser.parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
