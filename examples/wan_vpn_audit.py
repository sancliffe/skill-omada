#!/usr/bin/env python3
"""Read-only Omada WAN, VPN, and DHCP reservation audit."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    wan = [
        {"gateway": gw.name, "port": p.port_number, "name": p.name, "link": p.link_status.name,
         "internet": p.wan_connected or p.ipv6_wan_connected}
        for gw in await site.get_gateways()
        for p in gw.port_status
        if p.mode.name == "WAN"
    ]
    # The library skips a VPN category whose request fails, so zero is not proof of no VPN.
    vpn = [{"name": v.name, "category": str(v.category), "type": v.vpn_type_name, "enabled": v.enabled}
           for v in await site.get_vpn_policies()]
    reservations = len(await site.get_dhcp_reservations())
    payload = {"wan_ports": wan, "vpn_policies": vpn, "dhcp_reservation_count": reservations}
    lines = [f"WAN {w['gateway']}/{w['name']}\tlink={w['link']}\tinternet={w['internet']}" for w in wan]
    lines += [f"VPN {v['name']}\t{v['category']}\t{v['type']}\tenabled={v['enabled']}" for v in vpn]
    return payload, [f"WAN_PORTS: {len(wan)} VPN_POLICIES: {len(vpn)} DHCP_RESERVATIONS: {reservations}", *lines]


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser(__doc__)
    args = parser.parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
