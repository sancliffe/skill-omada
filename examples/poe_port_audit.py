#!/usr/bin/env python3
"""Read-only Omada switch PoE port audit."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    rows = []
    switches = [d for d in await site.get_devices() if d.type == "switch"]
    for switch in switches:
        for p in await site.get_switch_ports(switch):
            if not p.supports_poe:
                continue
            status = p.port_status
            rows.append({"switch": switch.name, "port": p.port, "poe_mode": p.poe_mode.name,
                         "powering": status.poe_active, "power_w": status.poe_power})
    lines = [f"{r['switch']} p{r['port']}\tpoe={r['poe_mode']}\tpowering={r['powering']}\twatts={r['power_w']}" for r in rows]
    return {"switch_count": len(switches), "poe_ports": rows}, [f"SWITCHES: {len(switches)} POE_PORTS: {len(rows)}", *lines]


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser(__doc__)
    args = parser.parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
