#!/usr/bin/env python3
"""Read-only top talkers by client traffic volume."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit, safe_int  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    rows = []
    async for client in site.get_connected_clients():
        raw = client.raw_data
        down, up = raw.get("trafficDown"), raw.get("trafficUp")
        rows.append({"name": raw.get("name") or raw.get("hostName") or "<unnamed>", "mac": client.mac,
                     "down_bytes": down, "up_bytes": up, "total_bytes": safe_int(down) + safe_int(up)})
    rows.sort(key=lambda r: r["total_bytes"], reverse=True)
    top = rows[:25]
    payload = {"client_count": len(rows), "total_bytes": sum(r["total_bytes"] for r in rows),
               "clients_without_counters": sum(1 for r in rows if r["down_bytes"] is None and r["up_bytes"] is None),
               "top_clients": top}
    lines = [f"{r['name']}\t{r['mac']}\tdown={r['down_bytes']}\tup={r['up_bytes']}" for r in top]
    return payload, lines


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser(__doc__).parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
