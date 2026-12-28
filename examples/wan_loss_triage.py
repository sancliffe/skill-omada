#!/usr/bin/env python3
"""Read-only triage for intermittent internet loss on Omada SDN gateways."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _common import build_arg_parser, run_audit  # noqa: E402


def assess_wan_ports(ports: list[dict[str, Any]]) -> dict[str, Any]:
    down_ports = [p for p in ports if not p.get("internet_connected")]
    return {
        "wan_port_count": len(ports),
        "offline_wan_count": len(down_ports),
        "failover_ready": sum(1 for p in ports if p.get("internet_connected")) >= 2,
        "not_checked": [
            "WAN RTT / jitter / packet-loss percentage (run Tools > Network Check)",
            "ISP upstream outage / PPPoE session drop logs",
            "routing table & NAT/port-forwarding runtime state",
        ],
        "offline_ports": down_ports,
    }


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    ports: list[dict[str, Any]] = []
    for gw in await site.get_gateways():
        for p in getattr(gw, "port_status", []) or []:
            mode = getattr(getattr(p, "mode", None), "name", "")
            if mode != "WAN":
                continue
            connected = bool(getattr(p, "wan_connected", False) or getattr(p, "ipv6_wan_connected", False))
            ports.append({
                "gateway": getattr(gw, "name", "<gw>"),
                "port": getattr(p, "name", "WAN"),
                "link": getattr(getattr(p, "link_status", None), "name", "not checked"),
                "internet_connected": connected,
            })
    report = assess_wan_ports(ports)
    lines = [
        f"WAN_PORTS: {report['wan_port_count']} OFFLINE: {report['offline_wan_count']} FAILOVER_READY: {report['failover_ready']}",
        *[f"DOWN	{p['gateway']}	{p['port']}	link={p['link']}" for p in report["offline_ports"]],
    ]
    return report, lines


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser(__doc__)
    args = parser.parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
