#!/usr/bin/env python3
"""Read-only gateway WAN and VPN policy readiness audit (ACL rules are not exposed by the library)."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    gateways = await site.get_gateways()
    wan_ports = [
        {"gateway": gw.name, "port": p.port_number, "name": p.name, "link": p.link_status.name,
         "connected": bool(p.wan_connected or p.ipv6_wan_connected)}
        for gw in gateways for p in gw.port_status if p.mode.name == "WAN"
    ]
    # The library skips a VPN category whose request fails, so zero is not proof of none.
    vpn = [{"name": v.name, "category": str(v.category), "type": v.vpn_type_name, "enabled": v.enabled}
           for v in await site.get_vpn_policies()]
    warnings = []
    if wan_ports and not any(w["connected"] for w in wan_ports):
        warnings.append("No WAN port reports an internet connection.")
    payload = {"gateway_count": len(gateways), "wan_port_count": len(wan_ports), "vpn_policy_count": len(vpn),
               "warnings": warnings, "wan_ports": wan_ports, "vpn_policies": vpn, "acl_checked": False}
    line = f"gateways={len(gateways)} wan_ports={len(wan_ports)} vpn_policies={len(vpn)} acl=not-checked"
    return payload, [line, *warnings]


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser(__doc__).parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
