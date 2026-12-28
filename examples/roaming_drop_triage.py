#!/usr/bin/env python3
"""Read-only triage for Wi-Fi clients dropping while roaming on Omada SDN."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _common import build_arg_parser, run_audit, safe_attr, safe_float, safe_str  # noqa: E402

BANDS = {0: "2.4GHz", 1: "5GHz-1", 2: "5GHz-2", 3: "6GHz"}


def analyze_wireless_clients(clients: list[dict[str, Any]], weak_rssi_threshold: float = -78.0) -> dict[str, Any]:
    candidates: list[dict[str, Any]] = []
    missing_rssi = 0
    for c in clients:
        rssi = c.get("rssi")
        if rssi is None:
            missing_rssi += 1
            continue
        rssi_val = safe_float(rssi, default=0.0)
        if rssi_val <= weak_rssi_threshold:
            candidates.append({
                "name": c.get("name", "<unnamed>"),
                "mac": c.get("mac", "<unknown>"),
                "ap": c.get("ap", "not checked"),
                "band": c.get("band", "not checked"),
                "rssi_dbm": rssi_val,
                "reason": "weak_rssi_sticky_or_edge_drop",
            })

    return {
        "wireless_client_count": len(clients),
        "weak_rssi_threshold_dbm": weak_rssi_threshold,
        "roaming_drop_candidates": len(candidates),
        "missing_rssi_count": missing_rssi,
        "not_checked": [
            "802.11k/v/r fast-roaming transition history",
            "client disassociation/deauth event logs",
            "DFS radar/channel-switch events",
        ],
        "candidates": candidates,
    }


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    wireless_rows: list[dict[str, Any]] = []
    async for client in site.get_connected_clients():
        if not getattr(client, "is_wireless", False):
            continue
        raw = getattr(client, "raw_data", {}) or {}
        if not isinstance(raw, dict):
            raw = {}
        wireless_rows.append({
            "name": safe_str(raw.get("name") or raw.get("hostName"), "<unnamed>"),
            "mac": safe_str(safe_attr(client, "mac"), "<unknown>"),
            "ap": safe_str(raw.get("apName"), "not checked"),
            "band": BANDS.get(raw.get("radioId"), "not checked"),
            "rssi": raw.get("rssi"),
        })
    report = analyze_wireless_clients(wireless_rows)
    lines = [
        f"WIRELESS_CLIENTS: {report['wireless_client_count']} CANDIDATES: {report['roaming_drop_candidates']}",
        *[f"CANDIDATE	{c['name']}	{c['mac']}	ap={c['ap']}	rssi={c['rssi_dbm']}" for c in report["candidates"]],
    ]
    return report, lines


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser(__doc__)
    parser.add_argument("--weak-rssi", type=float, default=-78.0, help="RSSI threshold in dBm (default: -78.0).")
    args = parser.parse_args(argv)
    if args.weak_rssi > 0:
        print("Invalid --weak-rssi: expected negative dBm value", file=sys.stderr)
        return 2
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
