#!/usr/bin/env python3
"""Read-only Omada wireless client roaming, band, and RSSI hygiene audit."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


def classify_rssi(rssi: int | float | None) -> str:
    if rssi is None:
        return "unknown"
    if rssi <= -78:
        return "weak"
    if rssi <= -67:
        return "fair"
    return "good"


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    clients: list[dict[str, Any]] = []
    get_clients = getattr(site, "get_connected_clients", None)
    if callable(get_clients):
        async for c in get_clients():
            if not getattr(c, "is_wireless", False):
                continue
            raw = getattr(c, "raw_data", {}) or {}
            rssi = raw.get("rssi") if isinstance(raw, dict) else None
            band = raw.get("radio") or raw.get("wifiMode") or "unknown" if isinstance(raw, dict) else "unknown"
            entry = {
                "name": raw.get("name") or raw.get("hostName") or "<unnamed>" if isinstance(raw, dict) else "<unnamed>",
                "mac": getattr(c, "mac", ""),
                "ssid": raw.get("ssid") if isinstance(raw, dict) else None,
                "band": band,
                "rssi": rssi,
                "signal_health": classify_rssi(rssi),
            }
            clients.append(entry)

    weak_count = sum(1 for c in clients if c["signal_health"] == "weak")
    payload = {
        "wireless_client_count": len(clients),
        "weak_signal_count": weak_count,
        "clients": clients,
    }
    lines = [
        f"{c['name']}\t{c['mac']}\tssid={c['ssid']}\tband={c['band']}\trssi={c['rssi']}\t{c['signal_health']}"
        for c in clients
    ]
    return payload, lines


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser("Audit wireless client RSSI, band distribution, and roaming hygiene (read-only).")
    args = parser.parse_args(argv)
    return run_audit(collect, site_override=args.site, as_json=args.json)


if __name__ == "__main__":
    raise SystemExit(main())
