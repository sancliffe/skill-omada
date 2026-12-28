#!/usr/bin/env python3
"""Read-only AP isolation, missed-heartbeat, and wireless-uplink check."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    rows = []
    for d in await site.get_devices():
        if d.type != "ap":
            continue
        category = d.status_category.name
        wireless = "WIRELESS" in d.status.name
        uplink = None
        if category == "CONNECTED":
            ap = await site.get_access_point(d)
            wireless = wireless or ap.wireless_linked
            wired = ap.raw_data.get("wiredUplink") or {}
            uplink = wired.get("name")
        rows.append({"name": d.name, "mac": d.mac, "status": d.status.name, "category": category,
                     "wireless_uplink": wireless, "wired_uplink_name": uplink,
                     "needs_attention": category in {"ISOLATED", "HEARTBEAT_MISSED", "DISCONNECTED"}})
    attention = sum(1 for r in rows if r["needs_attention"])
    payload = {"ap_count": len(rows), "needs_attention_count": attention,
               "wireless_uplink_count": sum(1 for r in rows if r["wireless_uplink"]), "access_points": rows}
    lines = [f"{r['name']}\t{r['category']}\t{r['status']}\twireless_uplink={r['wireless_uplink']}" for r in rows]
    return payload, [f"APS: {len(rows)} NEEDS_ATTENTION: {attention}", *lines]


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser(__doc__).parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
