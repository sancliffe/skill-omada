#!/usr/bin/env python3
"""Read-only Omada telemetry gathering for devices, PoE, clients, and WAN metrics."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


def format_prometheus_metrics(telemetry: dict[str, Any], prefix: str = "omada") -> list[str]:
    """Render a flat telemetry dict into Prometheus exposition lines."""
    lines: list[str] = []
    for key in (
        "device_total",
        "device_connected",
        "switch_port_total",
        "switch_port_up",
        "poe_active_ports",
        "poe_total_power_w",
        "client_total",
        "client_wireless",
        "gateway_wan_connected",
    ):
        val = telemetry.get(key)
        if isinstance(val, (int, float)):
            lines.append(f"{prefix}_{key} {val}")
    return lines


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    devices = await site.get_devices()
    device_total = len(devices)
    device_connected = sum(
        1 for d in devices if getattr(getattr(d, "status_category", None), "name", "") == "CONNECTED"
    )

    switch_port_total = 0
    switch_port_up = 0
    poe_active_ports = 0
    poe_total_power_w = 0.0

    for dev in devices:
        if getattr(dev, "type", None) != "switch":
            continue
        for p in await site.get_switch_ports(dev):
            switch_port_total += 1
            status = getattr(p, "port_status", None)
            link_status = getattr(getattr(status, "link_status", None), "name", "")
            if link_status == "LINK_UP":
                switch_port_up += 1
            if getattr(status, "poe_active", False):
                poe_active_ports += 1
                power = getattr(status, "poe_power", None)
                if isinstance(power, (int, float)):
                    poe_total_power_w += float(power)

    client_total = 0
    client_wireless = 0
    get_clients = getattr(site, "get_connected_clients", None)
    if callable(get_clients):
        async for c in get_clients():
            client_total += 1
            if getattr(c, "is_wireless", False):
                client_wireless += 1

    gateways = await site.get_gateways()
    gateway_wan_connected = sum(
        1
        for gw in gateways
        for p in getattr(gw, "port_status", []) or []
        if getattr(getattr(p, "mode", None), "name", "") == "WAN"
        and (getattr(p, "wan_connected", False) or getattr(p, "ipv6_wan_connected", False))
    )

    telemetry = {
        "device_total": device_total,
        "device_connected": device_connected,
        "switch_port_total": switch_port_total,
        "switch_port_up": switch_port_up,
        "poe_active_ports": poe_active_ports,
        "poe_total_power_w": round(poe_total_power_w, 2),
        "client_total": client_total,
        "client_wireless": client_wireless,
        "gateway_wan_connected": gateway_wan_connected,
    }
    lines = [
        f"devices={device_connected}/{device_total} ports_up={switch_port_up}/{switch_port_total} "
        f"poe_ports={poe_active_ports} poe_w={telemetry['poe_total_power_w']} "
        f"clients={client_wireless}/{client_total} wan_up={gateway_wan_connected}"
    ]
    return telemetry, lines


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser("Gather read-only Omada telemetry metrics (devices, PoE, clients, WAN).")
    args = parser.parse_args(argv)
    return run_audit(collect, site_override=args.site, as_json=args.json)


if __name__ == "__main__":
    raise SystemExit(main())
