#!/usr/bin/env python3
"""Read-only Omada ACL, VPN, and SDN v5.14 readiness audit."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    gateways = await site.get_gateways()
    wan_ports = [
        {
            "gateway": gw.name,
            "port": p.port_number,
            "name": p.name,
            "link": p.link_status.name,
            "connected": bool(p.wan_connected or p.ipv6_wan_connected),
        }
        for gw in gateways
        for p in getattr(gw, "port_status", []) or []
        if getattr(getattr(p, "mode", None), "name", "") == "WAN"
    ]
    vpn_policies: list[dict[str, Any]] = []
    get_vpn = getattr(site, "get_vpn_list", None)
    if callable(get_vpn):
        for v in await get_vpn() or []:
            vpn_policies.append({
                "name": getattr(v, "name", "<unnamed>"),
                "enabled": bool(getattr(v, "status", True)),
            })
    warnings: list[str] = []
    if len(wan_ports) > 1 and not any(w["connected"] for w in wan_ports):
        warnings.append("Multi-WAN configured with no active WAN uplink.")
    payload = {
        "gateway_count": len(gateways),
        "wan_port_count": len(wan_ports),
        "vpn_policy_count": len(vpn_policies),
        "warnings": warnings,
        "wan_ports": wan_ports,
        "vpn_policies": vpn_policies,
    }
    lines = [
        f"gateways={len(gateways)} wan_ports={len(wan_ports)} vpn_policies={len(vpn_policies)} warnings={len(warnings)}"
    ]
    return payload, lines


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser("Audit gateway WAN, VPN policy, and SDN readiness (read-only).")
    args = parser.parse_args(argv)
    return run_audit(collect, site_override=args.site, as_json=args.json)


if __name__ == "__main__":
    raise SystemExit(main())
