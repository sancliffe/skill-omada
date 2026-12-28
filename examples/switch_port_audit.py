#!/usr/bin/env python3
"""Read-only Omada switch port link-state, PoE, and profile audit."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


async def collect_ports(site: Any, down_only: bool) -> tuple[int, list[dict[str, Any]]]:
    from tplink_omada_client.definitions import LinkStatus

    rows = []
    switches = [d for d in await site.get_devices() if d.type == "switch"]
    for switch in switches:
        for p in await site.get_switch_ports(switch):
            link_up = p.port_status.link_status == LinkStatus.LINK_UP
            if down_only and link_up:
                continue
            rows.append({"switch": switch.name, "mac": switch.mac, "port": p.port, "profile": p.profile_name,
                         "disabled": p.is_disabled, "link_up": link_up, "poe_mode": p.poe_mode.name})
    return len(switches), rows


def _collector(down_only: bool):
    async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
        count, rows = await collect_ports(site, down_only)
        lines = [f"{r['switch']} p{r['port']}\tlink_up={r['link_up']}\tpoe={r['poe_mode']}\tprofile={r['profile']}" for r in rows]
        payload = {"switch_count": count, "port_count": len(rows), "down_only": down_only, "ports": rows}
        return payload, [f"SWITCHES: {count} PORTS: {len(rows)}", *lines]

    return collect


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser(__doc__)
    parser.add_argument("--down-only", action="store_true", help="Show only link-down ports.")
    args = parser.parse_args(argv)
    return run_audit(args, _collector(args.down_only))


if __name__ == "__main__":
    raise SystemExit(main())
