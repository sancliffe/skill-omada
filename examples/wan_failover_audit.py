#!/usr/bin/env python3
"""Read-only Omada WAN uplink status, failover readiness, and latency audit."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit, safe_attr, safe_float  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    ports: list[dict[str, Any]] = []
    get_wan = getattr(site, "get_wan_ports", None) or getattr(site, "get_internet_ports", None)
    if callable(get_wan):
        raw_ports = await get_wan() or []
        for p in raw_ports:
            name = str(safe_attr(p, "name", "port_name", default="WAN"))
            status = str(safe_attr(p, "status", "link_status", default="unknown")).lower()
            latency_ms = safe_float(safe_attr(p, "latency_ms", "latency", default=0.0))
            loss_pct = safe_float(safe_attr(p, "packet_loss", "loss_pct", default=0.0))
            healthy = status in {"up", "connected", "online", "active"} and loss_pct < 5.0
            ports.append({
                "name": name,
                "status": status,
                "latency_ms": latency_ms,
                "packet_loss_pct": loss_pct,
                "healthy": healthy,
            })

    healthy_count = sum(1 for p in ports if p["healthy"])
    failover_ready = healthy_count >= 2
    payload = {
        "wan_port_count": len(ports),
        "healthy_wan_count": healthy_count,
        "failover_ready": failover_ready,
        "ports": ports,
    }
    lines = [
        f"{p['name']}\tstatus={p['status']}\tlatency={p['latency_ms']}ms\tloss={p['packet_loss_pct']}%\thealthy={p['healthy']}"
        for p in ports
    ]
    return payload, lines


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser("Audit Omada WAN uplinks, latency, packet loss, and failover readiness (read-only).")
    args = parser.parse_args(argv)
    return run_audit(collect, site_override=args.site, as_json=args.json)


if __name__ == "__main__":
    raise SystemExit(main())
