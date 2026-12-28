#!/usr/bin/env python3
"""Read-only wireless client RSSI and band snapshot (roaming history is not exposed)."""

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


BANDS = {0: "2.4GHz", 1: "5GHz-1", 2: "5GHz-2", 3: "6GHz"}


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    clients = []
    async for c in site.get_connected_clients():
        if not c.is_wireless:
            continue
        raw = c.raw_data
        rssi = raw.get("rssi")
        clients.append({"name": raw.get("name") or raw.get("hostName") or "<unnamed>", "mac": c.mac,
                        "ssid": raw.get("ssid"), "ap": raw.get("apName"),
                        "band": BANDS.get(raw.get("radioId"), "unknown"), "rssi": rssi,
                        "signal_health": classify_rssi(rssi)})
    weak = sum(1 for c in clients if c["signal_health"] == "weak")
    payload = {"wireless_client_count": len(clients), "weak_signal_count": weak, "clients": clients}
    lines = [f"{c['name']}\t{c['mac']}\tssid={c['ssid']}\tap={c['ap']}\tband={c['band']}\t"
             f"rssi={c['rssi']}\t{c['signal_health']}" for c in clients]
    return payload, lines


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser(__doc__).parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
