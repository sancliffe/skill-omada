#!/usr/bin/env python3
"""Read-only Omada client bandwidth and top-talker hygiene audit."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit, safe_attr, safe_dict, safe_int  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    rows: list[dict[str, Any]] = []
    get_clients = getattr(site, "get_connected_clients", None)
    if callable(get_clients):
        async for client in get_clients():
            raw = safe_dict(safe_attr(client, "raw_data", default={}))
            rx_bytes = safe_int(safe_attr(client, "rx_bytes", default=raw.get("rxBytes", 0)))
            tx_bytes = safe_int(safe_attr(client, "tx_bytes", default=raw.get("txBytes", 0)))
            total_bytes = rx_bytes + tx_bytes
            rows.append({
                "name": str(safe_attr(client, "name", default=raw.get("hostName") or "<unnamed>")),
                "mac": str(safe_attr(client, "mac", default="")).lower(),
                "rx_bytes": rx_bytes,
                "tx_bytes": tx_bytes,
                "total_bytes": total_bytes,
            })

    rows.sort(key=lambda item: item["total_bytes"], reverse=True)
    top_rows = rows[:25]
    total_volume = sum(item["total_bytes"] for item in rows)
    payload = {
        "client_count": len(rows),
        "total_bytes": total_volume,
        "top_clients": top_rows,
    }
    lines = [
        f"{item['name']}\t{item['mac']}\trx={item['rx_bytes']}\ttx={item['tx_bytes']}\ttotal={item['total_bytes']}"
        for item in top_rows
    ]
    return payload, lines


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser("Audit Omada connected clients by RX/TX byte volume (read-only).")
    args = parser.parse_args(argv)
    return run_audit(collect, site_override=args.site, as_json=args.json)


if __name__ == "__main__":
    raise SystemExit(main())
