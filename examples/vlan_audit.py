#!/usr/bin/env python3
"""Read-only Omada VLAN and LAN network audit."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    rows = [
        {"name": n.name, "vlan_id": n.vlan_id, "purpose": n.purpose, "subnet": n.gateway_subnet,
         "dhcp_enabled": n.dhcp_enabled}
        for n in await site.get_lan_networks()
    ]
    lines = [f"VLAN {r['vlan_id']}\t{r['name']}\tpurpose={r['purpose']}\tsubnet={r['subnet']}\tdhcp={r['dhcp_enabled']}" for r in rows]
    return {"lan_network_count": len(rows), "networks": rows}, [f"LAN_NETWORKS: {len(rows)}", *lines]


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser(__doc__)
    args = parser.parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
