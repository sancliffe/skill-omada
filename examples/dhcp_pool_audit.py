#!/usr/bin/env python3
"""Read-only Omada DHCP reservation and duplicate-IP hygiene audit."""

from __future__ import annotations

import pathlib
import sys
from collections import Counter
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit, safe_attr  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    reservations = await site.get_dhcp_reservations()
    rows: list[dict[str, Any]] = []
    ip_counts: Counter[str] = Counter()
    mac_counts: Counter[str] = Counter()

    for r in reservations:
        name = str(safe_attr(r, "client_name", "description", default="<unnamed>"))
        mac = str(safe_attr(r, "mac", default="")).lower()
        ip = str(safe_attr(r, "ip", default=""))
        network = str(safe_attr(r, "net_name", "network", default="default"))
        enabled = bool(safe_attr(r, "status", "enabled", default=True))
        if ip:
            ip_counts[ip] += 1
        if mac:
            mac_counts[mac] += 1
        rows.append({
            "name": name,
            "mac": mac,
            "ip": ip,
            "network": network,
            "enabled": enabled,
        })

    duplicate_ips = sorted(ip for ip, cnt in ip_counts.items() if cnt > 1)
    duplicate_macs = sorted(mac for mac, cnt in mac_counts.items() if cnt > 1)
    payload = {
        "reservation_count": len(rows),
        "disabled_count": sum(1 for r in rows if not r["enabled"]),
        "duplicate_ips": duplicate_ips,
        "duplicate_macs": duplicate_macs,
        "reservations": rows,
    }
    lines = [
        f"{r['name']}\t{r['mac']}\t{r['ip']}\tnet={r['network']}\tenabled={r['enabled']}"
        for r in rows
    ]
    return payload, lines


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser("Audit Omada DHCP reservations for disabled entries and duplicate IP/MACs (read-only).")
    args = parser.parse_args(argv)
    return run_audit(collect, site_override=args.site, as_json=args.json)


if __name__ == "__main__":
    raise SystemExit(main())
