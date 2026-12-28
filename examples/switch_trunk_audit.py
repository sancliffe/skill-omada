#!/usr/bin/env python3
"""Read-only Omada switch LAG/trunk and uplink port hygiene audit."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit, safe_attr, safe_bool, safe_int  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    lags: list[dict[str, Any]] = []
    get_lags = getattr(site, "get_lag_groups", None) or getattr(site, "get_trunk_groups", None)
    if callable(get_lags):
        raw_lags = await get_lags() or []
        for lag in raw_lags:
            name = str(safe_attr(lag, "name", "group_name", default="<unnamed-lag>"))
            members = safe_list(safe_attr(lag, "ports", "member_ports", default=[]))
            active_members = safe_int(safe_attr(lag, "active_ports", "active_count", default=len(members)))
            lacp = safe_bool(safe_attr(lag, "lacp", "lacp_enabled", default=False))
            degraded = len(members) > 0 and active_members < len(members)
            lags.append({
                "name": name,
                "member_count": len(members),
                "active_members": active_members,
                "lacp": lacp,
                "degraded": degraded,
            })

    degraded_count = sum(1 for item in lags if item["degraded"])
    payload = {
        "lag_count": len(lags),
        "degraded_lag_count": degraded_count,
        "lags": lags,
    }
    lines = [
        f"{item['name']}\tmembers={item['active_members']}/{item['member_count']}\t"
        f"lacp={item['lacp']}\tdegraded={item['degraded']}"
        for item in lags
    ]
    return payload, lines


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser("Audit Omada switch LAG/trunk groups and degraded member links (read-only).")
    args = parser.parse_args(argv)
    return run_audit(collect, site_override=args.site, as_json=args.json)


if __name__ == "__main__":
    raise SystemExit(main())
