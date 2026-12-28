#!/usr/bin/env python3
"""Read-only DHCP reservation hygiene: disabled entries and duplicate IP/MACs (not pool usage)."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402
from collections import Counter


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    rows = [{"name": r.client_name or r.description or "<unnamed>", "mac": r.mac.lower(), "ip": r.ip,
             "network": r.net_name, "enabled": r.status} for r in await site.get_dhcp_reservations()]
    dup_ips = sorted(k for k, n in Counter(r["ip"] for r in rows).items() if n > 1)
    dup_macs = sorted(k for k, n in Counter(r["mac"] for r in rows).items() if n > 1)
    payload = {"reservation_count": len(rows), "disabled_count": sum(1 for r in rows if r["enabled"] is False),
               "duplicate_ips": dup_ips, "duplicate_macs": dup_macs, "reservations": rows}
    lines = [f"{r['name']}\t{r['mac']}\t{r['ip']}\tnet={r['network']}\tenabled={r['enabled']}" for r in rows]
    return payload, lines


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser(__doc__).parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
