#!/usr/bin/env python3
"""Detect Omada telemetry and site baseline drift for CI/Antigravity/Gemini checks."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_THRESHOLDS: dict[str, float] = {
    "wan_loss_pct_max": 2.0,
    "wan_rtt_ms_max": 100.0,
    "poe_util_ratio_max": 0.85,
    "dhcp_util_pct_max": 85.0,
    "wifi_retry_pct_max": 15.0,
}


def evaluate_drift(
    baseline: dict[str, Any],
    current: dict[str, Any],
    thresholds: dict[str, float] | None = None,
) -> dict[str, Any]:
    th = {**DEFAULT_THRESHOLDS, **(thresholds or {})}
    b_checks = baseline.get("checks", baseline)
    c_checks = current.get("checks", current)

    alerts: list[dict[str, Any]] = []

    b_wan = b_checks.get("wan", {})
    c_wan = c_checks.get("wan", {})
    loss = float(c_wan.get("loss_pct") or 0.0)
    if loss > th["wan_loss_pct_max"]:
        alerts.append({
            "metric": "wan.loss_pct",
            "severity": "critical" if loss >= th["wan_loss_pct_max"] * 2 else "warning",
            "baseline": b_wan.get("loss_pct"),
            "current": loss,
            "threshold": th["wan_loss_pct_max"],
        })

    rtt = float(c_wan.get("rtt_ms") or 0.0)
    if rtt > th["wan_rtt_ms_max"]:
        alerts.append({
            "metric": "wan.rtt_ms",
            "severity": "warning",
            "baseline": b_wan.get("rtt_ms"),
            "current": rtt,
            "threshold": th["wan_rtt_ms_max"],
        })

    c_sw = c_checks.get("switching", {})
    budget = float(c_sw.get("poe_budget_w") or 0.0)
    alloc = float(c_sw.get("poe_allocated_w") or 0.0)
    if budget > 0 and (alloc / budget) > th["poe_util_ratio_max"]:
        alerts.append({
            "metric": "switching.poe_util_ratio",
            "severity": "critical" if (alloc / budget) >= 0.95 else "warning",
            "baseline": baseline.get("checks", {}).get("switching", {}).get("poe_allocated_w"),
            "current": alloc,
            "threshold": round(budget * th["poe_util_ratio_max"], 2),
        })

    c_dhcp = c_checks.get("dhcp", {})
    dhcp_util = float(c_dhcp.get("pool_utilization_pct") or 0.0)
    if dhcp_util > th["dhcp_util_pct_max"]:
        alerts.append({
            "metric": "dhcp.pool_utilization_pct",
            "severity": "warning",
            "baseline": b_checks.get("dhcp", {}).get("pool_utilization_pct"),
            "current": dhcp_util,
            "threshold": th["dhcp_util_pct_max"],
        })

    c_wifi = c_checks.get("wireless", {})
    retry = float(c_wifi.get("avg_retry_pct") or 0.0)
    if retry > th["wifi_retry_pct_max"]:
        alerts.append({
            "metric": "wireless.avg_retry_pct",
            "severity": "warning",
            "baseline": b_checks.get("wireless", {}).get("avg_retry_pct"),
            "current": retry,
            "threshold": th["wifi_retry_pct_max"],
        })

    needed = {"wan.loss_pct": ("wan", "loss_pct"), "wan.rtt_ms": ("wan", "rtt_ms"),
              "switching.poe_allocated_w": ("switching", "poe_allocated_w"),
              "switching.poe_budget_w": ("switching", "poe_budget_w"),
              "dhcp.pool_utilization_pct": ("dhcp", "pool_utilization_pct"),
              "wireless.avg_retry_pct": ("wireless", "avg_retry_pct")}
    not_checked = [name for name, (section, key) in needed.items()
                   if (c_checks.get(section) or {}).get(key) is None]

    status = "incomplete" if not_checked else "ok"
    if any(a["severity"] == "critical" for a in alerts):
        status = "critical"
    elif alerts:
        status = "warning"

    return {
        "schema_version": "1.0.0",
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
        "status": status,
        "alert_count": len(alerts),
        "not_checked": not_checked,
        "alerts": alerts,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Omada baseline drift guard")
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--current", type=Path, required=True)
    parser.add_argument("--policy", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--strict", action="store_true", help="Exit 1 on warning too. Exit 3 means some metrics were not checked.")
    args = parser.parse_args(argv)

    baseline = json.loads(args.baseline.read_text(encoding="utf-8"))
    current = json.loads(args.current.read_text(encoding="utf-8"))
    thresholds = json.loads(args.policy.read_text(encoding="utf-8")).get("thresholds", {}) if args.policy else None

    result = evaluate_drift(baseline, current, thresholds)
    encoded = json.dumps(result, indent=2)
    if args.out:
        args.out.write_text(encoded + "\n", encoding="utf-8")
    else:
        print(encoded)

    if result["status"] == "critical" or (args.strict and result["status"] == "warning"):
        return 1
    if result["status"] == "incomplete":
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
