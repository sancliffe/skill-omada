#!/usr/bin/env python3
"""Read-only per-switch PoE draw. The library exposes no budget, so pass it with --budget."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


def parse_budget(text: str) -> tuple[str, float]:
    name, sep, watts = text.rpartition("=")
    if not sep or not name or float(watts) <= 0:
        raise ValueError(text)
    return name, float(watts)


def _collector(budgets: dict[str, float]):
    async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
        rows = []
        for d in await site.get_devices():
            if d.type != "switch":
                continue
            used = 0.0
            for p in await site.get_switch_ports(d):
                if p.supports_poe and p.port_status.poe_active:
                    used += p.port_status.poe_power or 0.0
            budget = budgets.get(d.name)
            pct = round(used / budget * 100, 1) if budget else None
            rows.append({"name": d.name, "model": d.model, "poe_used_w": round(used, 2), "poe_budget_w": budget,
                         "utilization_pct": pct, "high_load_risk": None if pct is None else pct >= 80})
        payload = {"switch_count": len(rows), "high_load_count": sum(1 for r in rows if r["high_load_risk"]),
                   "unmatched_budgets": sorted(set(budgets) - {r["name"] for r in rows}), "switches": rows}
        lines = [f"{r['name']}\t{r['poe_used_w']}W\tbudget={r['poe_budget_w']}\tpct={r['utilization_pct']}" for r in rows]
        return payload, lines

    return collect


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser(__doc__)
    parser.add_argument("--budget", action="append", default=[], type=parse_budget, metavar="SWITCH=WATTS",
                        help="Datasheet PoE budget for a switch; repeatable.")
    args = parser.parse_args(argv)
    return run_audit(args, _collector(dict(args.budget)))


if __name__ == "__main__":
    raise SystemExit(main())
