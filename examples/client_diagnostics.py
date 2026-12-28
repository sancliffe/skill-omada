#!/usr/bin/env python3
"""Read-only Omada active and known client diagnostics."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


def _row(client: Any) -> dict[str, Any]:
    raw = client.raw_data  # some fields are absent for some clients
    return {"name": raw.get("name") or raw.get("hostName") or "<unnamed>", "mac": client.mac,
            "ip": raw.get("ip"), "wireless": bool(client.is_wireless), "ssid": raw.get("ssid")}


def _collector(wireless_only: bool):
    async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
        rows = [_row(c) async for c in site.get_connected_clients()]
        known = len([c async for c in site.get_known_clients()])
        if wireless_only:
            rows = [r for r in rows if r["wireless"]]
        payload = {"active_clients": len(rows), "known_clients_total": known,
                   "wireless_only": wireless_only, "clients": rows}
        lines = [f"{r['name']}\t{r['mac']}\t{r['ip']}\twireless={r['wireless']}\tssid={r['ssid']}" for r in rows]
        return payload, [f"CLIENTS: {len(rows)} KNOWN: {known}", *lines]

    return collect


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser(__doc__)
    parser.add_argument("--wireless-only", action="store_true", help="Filter active clients to wireless.")
    args = parser.parse_args(argv)
    return run_audit(args, _collector(args.wireless_only))


if __name__ == "__main__":
    raise SystemExit(main())
