#!/usr/bin/env python3
"""Read-only WAN port link and internet state (latency and loss are not exposed)."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    ports = []
    for gw in await site.get_gateways():
        for p in gw.port_status:
            if p.mode.name != "WAN":
                continue
            online = bool(p.wan_connected or p.ipv6_wan_connected)
            ports.append({"gateway": gw.name, "port": p.port_number, "name": p.name,
                          "link": p.link_status.name, "internet_connected": online})
    healthy = sum(1 for p in ports if p["internet_connected"])
    payload = {"wan_port_count": len(ports), "healthy_wan_count": healthy,
               "two_or_more_wans_online": healthy >= 2, "failover_tested": False, "ports": ports}
    lines = [f"{p['gateway']} {p['name']}\tlink={p['link']}\tinternet={p['internet_connected']}" for p in ports]
    return payload, [f"WAN_PORTS: {len(ports)} ONLINE: {healthy}", *lines]


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser(__doc__).parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
