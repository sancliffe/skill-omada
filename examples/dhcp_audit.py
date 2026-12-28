#!/usr/bin/env python3
"""Read-only Omada DHCP reservation audit."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    networks = await site.get_lan_networks()
    rows = [
        {"name": r.client_name or r.description or "<unnamed>", "mac": r.mac, "ip": r.ip,
         "network": r.net_name, "enabled": r.status}
        for r in await site.get_dhcp_reservations()
    ]
    payload = {"lan_network_count": len(networks), "reservation_count": len(rows), "reservations": rows}
    lines = [f"{r['name']}\t{r['mac']}\t{r['ip']}\tnet={r['network']}\tenabled={r['enabled']}" for r in rows]
    return payload, [f"LAN_NETWORKS: {len(networks)} DHCP_RESERVATIONS: {len(rows)}", *lines]


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser(__doc__)
    args = parser.parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
