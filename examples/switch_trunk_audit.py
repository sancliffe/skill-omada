#!/usr/bin/env python3
"""Read-only list of switch ports configured for link aggregation, with link state."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    rows = []
    for d in await site.get_devices():
        if d.type != "switch":
            continue
        for p in await site.get_switch_ports(d):
            if p.raw_data.get("operation") != "aggregating":
                continue
            rows.append({"switch": d.name, "port": p.port, "disabled": p.is_disabled,
                         "link_up": p.port_status.link_status.name == "LINK_UP"})
    down = sum(1 for r in rows if not r["link_up"])
    payload = {"aggregated_port_count": len(rows), "aggregated_ports_down": down, "ports": rows}
    lines = [f"{r['switch']} p{r['port']}\tlink_up={r['link_up']}" for r in rows]
    return payload, [f"AGGREGATED_PORTS: {len(rows)} DOWN: {down}", *lines]


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser(__doc__).parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
