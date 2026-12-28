#!/usr/bin/env python3
"""Read-only triage for APs or switches going offline or isolating on Omada SDN."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _common import build_arg_parser, run_audit, status_name  # noqa: E402


def summarize_device_health(devices: list[dict[str, Any]], poe_ports: list[dict[str, Any]]) -> dict[str, Any]:
    offline = [d for d in devices if d.get("category") != "CONNECTED"]
    poe_inactive = [p for p in poe_ports if p.get("supports_poe") and not p.get("poe_active")]
    return {
        "device_count": len(devices),
        "offline_count": len(offline),
        "poe_inactive_count": len(poe_inactive),
        "not_checked": [
            "physical cable TDR / link-flap counters",
            "switch PoE datasheet budget (pass --budget to poe_budget_audit.py)",
            "controller event/alert history",
        ],
        "offline_devices": offline,
    }


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    devices = await site.get_devices()
    dev_rows = [
        {
            "name": getattr(d, "name", "<unnamed>"),
            "type": getattr(d, "type", "unknown"),
            "mac": getattr(d, "mac", "<unknown>"),
            "category": status_name(d, "status_category", "not checked"),
            "status": status_name(d, "status", "not checked"),
        }
        for d in devices
    ]
    poe_rows: list[dict[str, Any]] = []
    for d in devices:
        if getattr(d, "type", None) != "switch":
            continue
        for p in await site.get_switch_ports(d):
            status = getattr(p, "port_status", None)
            poe_rows.append({
                "switch": getattr(d, "name", "<switch>"),
                "port": getattr(p, "port", None),
                "supports_poe": bool(getattr(p, "supports_poe", False)),
                "poe_active": bool(getattr(status, "poe_active", False)),
            })
    report = summarize_device_health(dev_rows, poe_rows)
    lines = [
        f"DEVICES: {report['device_count']} OFFLINE: {report['offline_count']} POE_INACTIVE: {report['poe_inactive_count']}",
        *[f"OFFLINE	{d['name']}	{d['type']}	{d['category']}" for d in report["offline_devices"]],
    ]
    return report, lines


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser(__doc__)
    args = parser.parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
