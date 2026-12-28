#!/usr/bin/env python3
"""Collect read-only Omada evidence from a live controller (or a file) and rank findings.

Sample data is used only with --fixture. Anything not measured is listed in not_checked.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))

import _common  # noqa: E402
from _redact import redact_obj  # noqa: E402

SYMPTOMS = ("general", "wan_loss", "roaming_drop", "offline_ap", "poe_overload", "dhcp_exhaustion")
ALWAYS_UNCHECKED = [
    "wan.loss_pct", "wan.rtt_ms", "switching.port_errors", "wireless.avg_retry_pct",
    "wireless.channel_util_pct", "dhcp.pool_utilization_pct", "controller events and alerts",
]


async def _devices(site: Any, budgets: dict[str, float]) -> dict[str, Any]:
    rows = [{"name": d.name, "type": d.type, "status": d.status.name, "category": d.status_category.name}
            for d in await site.get_devices()]
    return {"total": len(rows), "degraded": [r for r in rows if r["category"] != "CONNECTED"]}


async def _wan(site: Any, budgets: dict[str, float]) -> dict[str, Any]:
    ports = [{"gateway": g.name, "port": p.name, "link": p.link_status.name,
              "online": bool(p.wan_connected or p.ipv6_wan_connected)}
             for g in await site.get_gateways() for p in g.port_status if p.mode.name == "WAN"]
    online = sum(1 for p in ports if p["online"])
    return {"primary_up": online > 0 if ports else None, "ports_total": len(ports), "ports_online": online,
            "ports": ports}


async def _switching(site: Any, budgets: dict[str, float]) -> dict[str, Any]:
    switches = []
    for d in await site.get_devices():
        if d.type != "switch" or d.status_category.name != "CONNECTED":
            continue
        ports = await site.get_switch_ports(d)
        draw = sum(p.port_status.poe_power or 0.0 for p in ports if p.supports_poe and p.port_status.poe_active)
        switches.append({"name": d.name, "poe_allocated_w": round(draw, 2), "poe_budget_w": budgets.get(d.name),
                         "ports_up": sum(1 for p in ports if p.port_status.link_status.name == "LINK_UP"),
                         "ports_total": len(ports)})
    # A site-wide ratio only means something for a single switch.
    one = switches[0] if len(switches) == 1 else {}
    return {"poe_allocated_w": round(sum(s["poe_allocated_w"] for s in switches), 2) if switches else None,
            "poe_budget_w": one.get("poe_budget_w"), "switches": switches}


async def _wireless(site: Any, budgets: dict[str, float]) -> dict[str, Any]:
    rssi = [c.raw_data.get("rssi") async for c in site.get_connected_clients() if c.is_wireless]
    measured = [v for v in rssi if v is not None]
    return {"client_count": len(rssi), "rssi_measured": len(measured),
            "low_rssi_clients": sum(1 for v in measured if v <= -78) if measured else None}


async def _dhcp(site: Any, budgets: dict[str, float]) -> dict[str, Any]:
    ips = [r.ip for r in await site.get_dhcp_reservations()]
    return {"reservation_count": len(ips), "conflicts": len({i for i in ips if ips.count(i) > 1})}


SECTIONS = {"devices": _devices, "wan": _wan, "switching": _switching, "wireless": _wireless, "dhcp": _dhcp}


async def collect_live(site_name: str, budgets: dict[str, float]) -> tuple[dict[str, Any], list[str]]:
    """One failing section is reported as not checked; it does not hide the others."""
    async def run(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
        checks, failed = {}, []
        for name, read in SECTIONS.items():
            try:
                checks[name] = await read(site, budgets)
            except Exception as err:  # report the type only; messages can carry URLs
                failed.append(f"{name} (request failed: {type(err).__name__})")
        return {"checks": checks}, failed

    payload, failed = await _common._run(run, site_name)
    return payload["checks"], failed


def build_fixture_telemetry(site: str) -> dict[str, Any]:
    return {
        "site": site,
        "wan": {
            "primary_up": True,
            "loss_pct": 4.2,
            "rtt_ms": 88.0,
            "failover_active": False,
        },
        "switching": {
            "poe_allocated_w": 112.0,
            "poe_budget_w": 120.0,
            "port_errors": 14,
            "mesh_isolated_aps": 0,
        },
        "wireless": {
            "avg_retry_pct": 18.5,
            "low_rssi_clients": 3,
            "channel_util_pct": 74.0,
        },
        "dhcp": {
            "pool_utilization_pct": 86.0,
            "conflicts": 1,
        },
    }


def evaluate_telemetry(telemetry: dict[str, Any], symptom: str) -> list[dict[str, Any]]:
    """Rank findings. "confidence" is an ordering weight, not a measured probability."""
    findings: list[dict[str, Any]] = []

    def add(fid: str, severity: str, weight: float, match: str, title: str, evidence: str, action: str) -> None:
        findings.append({"id": fid, "severity": severity, "title": title, "evidence": evidence,
                         "confidence": round(weight + (0.2 if symptom == match else 0), 2),
                         "recommended_action": action})

    degraded = (telemetry.get("devices") or {}).get("degraded") or []
    if degraded:
        add("DEV-001", "high", 0.75, "offline_ap", "Devices not fully connected",
            ", ".join(f"{d['name']}={d['category']}" for d in degraded),
            "Check uplink and PoE for each, then run mesh_isolation_audit.py.")

    wan = telemetry.get("wan") or {}
    loss = wan.get("loss_pct")
    total, online = wan.get("ports_total"), wan.get("ports_online")
    if (loss or 0) >= 2.0 or wan.get("primary_up") is False:
        add("WAN-001", "high", 0.7, "wan_loss", "WAN loss or no WAN online",
            f"primary_up={wan.get('primary_up')}, loss_pct={loss}", "Run Network Check and verify the ISP handoff.")
    elif total and online is not None and online < total:
        add("WAN-002", "medium", 0.6, "wan_loss", "A WAN port is offline", f"online={online}/{total}",
            "Confirm whether that port is meant to be in use.")

    sw = telemetry.get("switching") or {}
    switches = sw.get("switches") or [{"name": "site", **sw}]
    for item in switches:
        budget, used = item.get("poe_budget_w"), item.get("poe_allocated_w")
        if budget and used is not None and used / budget >= 0.90:
            add("POE-001", "high", 0.75, "poe_overload", "PoE draw near budget",
                f"switch={item.get('name')}, used_w={used}, budget_w={budget}",
                "Audit powered devices before adding load.")
    if (sw.get("port_errors") or 0) > 0:
        add("SW-002", "medium", 0.6, "general", "Switch port errors", f"port_errors={sw['port_errors']}",
            "Inspect cabling, optics and negotiation.")

    wl = telemetry.get("wireless") or {}
    if (wl.get("low_rssi_clients") or 0) > 0:
        add("WIFI-002", "medium", 0.6, "roaming_drop", "Clients with weak signal",
            f"low_rssi_clients={wl['low_rssi_clients']}", "Run roaming_drop_triage.py to see which AP each uses.")
    if (wl.get("avg_retry_pct") or 0) >= 15.0 or (wl.get("channel_util_pct") or 0) >= 75.0:
        add("WIFI-001", "medium", 0.65, "roaming_drop", "High wireless retries or airtime use",
            f"retry={wl.get('avg_retry_pct')}, util={wl.get('channel_util_pct')}", "Check channel overlap and TX power.")

    dhcp = telemetry.get("dhcp") or {}
    if (dhcp.get("pool_utilization_pct") or 0) >= 85.0:
        add("DHCP-001", "medium", 0.65, "dhcp_exhaustion", "DHCP pool nearly full",
            f"pool_utilization_pct={dhcp['pool_utilization_pct']}", "Review lease time and scope size.")
    if (dhcp.get("conflicts") or 0) > 0:
        add("DHCP-002", "medium", 0.6, "dhcp_exhaustion", "Duplicate DHCP reservation or conflict",
            f"conflicts={dhcp['conflicts']}", "Run dhcp_pool_audit.py to identify the addresses.")

    findings.sort(key=lambda f: f["confidence"], reverse=True)
    return findings


def _budget(text: str) -> tuple[str, float]:
    name, sep, watts = text.rpartition("=")
    if not sep or not name or float(watts) <= 0:
        raise ValueError(text)
    return name, float(watts)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read-only Omada diagnostic evidence collector.")
    parser.add_argument("--site", help="Site name (default: OMADA_SITE or Default).")
    parser.add_argument("--symptom", default="general", choices=SYMPTOMS)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--input", type=Path, help="Analyze a saved JSON file instead of the controller.")
    source.add_argument("--fixture", action="store_true", help="SAMPLE DATA for demos; never a real site.")
    parser.add_argument("--poe-budget", action="append", default=[], type=_budget, metavar="SWITCH=WATTS")
    parser.add_argument("--out", type=Path, help="Write the bundle to this file.")
    parser.add_argument("--json", action="store_true", help="Accepted for consistency; output is always JSON.")
    args = parser.parse_args(argv)
    site = args.site or os.environ.get("OMADA_SITE") or "Default"

    not_checked: list[str] = []
    if args.fixture:
        checks, mode = build_fixture_telemetry(site), "fixture"
    elif args.input:
        try:
            raw = json.loads(args.input.read_text(encoding="utf-8"))
            checks, mode = raw.get("checks", raw), "file"
            not_checked = raw.get("not_checked", [])
        except (OSError, ValueError, AttributeError) as err:
            print(f"Cannot read input: {err}", file=sys.stderr)
            return 2
    else:
        missing = [k for k in ("OMADA_URL", "OMADA_USERNAME", "OMADA_PASSWORD") if not os.environ.get(k)]
        if missing or _common.OmadaClient is None:
            why = f"missing {', '.join(missing)}" if missing else "tplink-omada-client is not installed"
            print(f"Cannot collect live evidence: {why}. No data was generated.", file=sys.stderr)
            return 2
        try:
            checks, failed = asyncio.run(collect_live(site, dict(args.poe_budget)))
        except _common.OmadaClientException as err:
            print(f"Omada request failed: {type(err).__name__}: {err}", file=sys.stderr)
            return 1
        mode = "live"
        not_checked = ALWAYS_UNCHECKED + failed
        if any(s["poe_budget_w"] is None for s in (checks.get("switching") or {}).get("switches", [])):
            not_checked.append("PoE headroom (pass --poe-budget SWITCH=WATTS)")

    checks = redact_obj(checks)
    bundle = {"schema_version": "1.1.0", "collected_at": datetime.now(timezone.utc).isoformat(),
              "site": site, "symptom": args.symptom, "mode": mode, "checks": checks,
              "not_checked": not_checked, "findings": evaluate_telemetry(checks, args.symptom)}
    text = json.dumps(bundle, indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
        print(f"mode={mode} findings={len(bundle['findings'])} not_checked={len(not_checked)} -> {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
