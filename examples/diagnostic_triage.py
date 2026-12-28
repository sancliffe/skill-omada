#!/usr/bin/env python3
"""Read-only site triage snapshot: degraded devices, WAN state, weak clients, next manual checks."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402
from datetime import datetime, timezone


MANUAL_CHECKS = [
    "Tools > Network Check (ping, traceroute, DNS lookup)",
    "Logs > Events and Alerts around the incident time",
    "Insights > Routing Table, VPN Status, Port Forwarding Status",
]


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    devices = await site.get_devices()
    degraded = [{"name": d.name, "type": d.type, "model": d.model, "mac": d.mac,
                 "status": d.status.name, "category": d.status_category.name}
                for d in devices if d.status_category.name != "CONNECTED"]
    wan_down = [{"gateway": gw.name, "port": p.name}
                for gw in await site.get_gateways() for p in gw.port_status
                if p.mode.name == "WAN" and not (p.wan_connected or p.ipv6_wan_connected)]
    clients, weak = 0, 0
    async for c in site.get_connected_clients():
        clients += 1
        rssi = c.raw_data.get("rssi")
        if c.is_wireless and rssi is not None and rssi <= -78:
            weak += 1
    payload = {"collected_at": datetime.now(timezone.utc).isoformat(), "device_count": len(devices),
               "client_count": clients, "weak_wireless_clients": weak, "degraded_devices": degraded,
               "wan_ports_offline": wan_down, "manual_ui_checks": MANUAL_CHECKS}
    lines = [f"devices={len(devices)} degraded={len(degraded)} clients={clients} weak={weak} wan_offline={len(wan_down)}",
             *[f"DEGRADED\t{d['name']}\t{d['category']}\t{d['status']}" for d in degraded],
             *[f"WAN_OFFLINE\t{w['gateway']}\t{w['port']}" for w in wan_down],
             *[f"CHECK\t{m}" for m in MANUAL_CHECKS]]
    return payload, lines


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser(__doc__).parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
