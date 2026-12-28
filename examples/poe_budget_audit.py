#!/usr/bin/env python3
"""Read-only Omada PoE power budget and port-draw risk audit."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit, safe_attr, safe_float, status_name  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    devices = await site.get_devices()
    switches: list[dict[str, Any]] = []
    high_load_count = 0

    for dev in devices:
        dev_type = str(safe_attr(dev, "type", default="")).lower()
        if "switch" not in dev_type and safe_attr(dev, "poe_budget", "poe_power") is None:
            continue
        budget = safe_float(safe_attr(dev, "poe_budget", "poe_max_power", default=0.0))
        used = safe_float(safe_attr(dev, "poe_power", "poe_used", "poe_consumption", default=0.0))
        util_pct = round((used / budget) * 100.0, 1) if budget > 0 else 0.0
        high_load = budget > 0 and util_pct >= 80.0
        if high_load:
            high_load_count += 1
        switches.append({
            "name": str(safe_attr(dev, "name", default="<unnamed>")),
            "model": str(safe_attr(dev, "model", default="unknown")),
            "status": status_name(dev, "status_category", "UNKNOWN"),
            "poe_used_w": used,
            "poe_budget_w": budget,
            "utilization_pct": util_pct,
            "high_load_risk": high_load,
        })

    payload = {
        "switch_count": len(switches),
        "high_load_count": high_load_count,
        "switches": switches,
    }
    lines = [
        f"{s['name']}\t{s['model']}\tstatus={s['status']}\tpoe={s['poe_used_w']}/{s['poe_budget_w']}W "
        f"({s['utilization_pct']}%)\trisk={s['high_load_risk']}"
        for s in switches
    ]
    return payload, lines


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser("Audit Omada switch PoE power budgets and high-utilization risks (read-only).")
    args = parser.parse_args(argv)
    return run_audit(collect, site_override=args.site, as_json=args.json)


if __name__ == "__main__":
    raise SystemExit(main())
