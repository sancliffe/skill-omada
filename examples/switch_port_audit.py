#!/usr/bin/env python3
"""Read-only switch port and link-state audit for TP-Link Omada SDN sites."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from typing import Any

from tplink_omada_client import OmadaSiteClient


def _env_bool(name: str, default: bool = True) -> bool:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


async def audit_switch_ports(
    site_override: str | None = None,
    down_only: bool = False,
    as_json: bool = False,
) -> int:
    missing = [k for k in ("OMADA_URL", "OMADA_USERNAME", "OMADA_PASSWORD") if not os.environ.get(k)]
    if missing:
        print(f"Missing required environment variables: {', '.join(missing)}", file=sys.stderr)
        return 2

    url = os.environ["OMADA_URL"].strip()
    username = os.environ["OMADA_USERNAME"]
    password = os.environ["OMADA_PASSWORD"]
    site = (site_override or os.environ.get("OMADA_SITE") or "Default").strip() or "Default"
    verify_ssl = _env_bool("OMADA_VERIFY_SSL", default=True)

    async with OmadaSiteClient(
        url=url,
        username=username,
        password=password,
        site=site,
        verify_ssl=verify_ssl,
    ) as client:
        devices = await client.get_devices()
        switches = [
            d for d in devices
            if str(getattr(d, "type", "")).lower() == "switch"
            or "switch" in str(getattr(d, "model", "")).lower()
        ]
        ports_data: list[dict[str, Any]] = []
        for sw in switches:
            sw_mac = getattr(sw, "mac", None)
            sw_name = str(getattr(sw, "name", None) or sw_mac or "<switch>")
            raw_ports = []
            if sw_mac and hasattr(client, "get_switch_ports"):
                raw_ports = await client.get_switch_ports(sw_mac)
            for p in raw_ports:
                link_up = bool(getattr(p, "link_status", getattr(p, "connected", False)))
                if down_only and link_up:
                    continue
                ports_data.append({
                    "switch": sw_name,
                    "mac": sw_mac,
                    "port": getattr(p, "port", getattr(p, "port_num", None)),
                    "profile": getattr(p, "profile_name", None) or getattr(p, "profile", None),
                    "link_up": link_up,
                    "poe_enabled": getattr(p, "poe", getattr(p, "poe_enable", None)),
                })

    payload = {
        "site": site,
        "switch_count": len(switches),
        "port_count": len(ports_data),
        "down_only": down_only,
        "ports": ports_data,
    }
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"SITE: {site} SWITCHES: {len(switches)} PORTS: {len(ports_data)}")
        for row in ports_data:
            print(
                f"{row['switch']} p{row['port']}\tlink_up={row['link_up']}\t"
                f"poe={row['poe_enabled']}\tprofile={row['profile']}"
            )
    return 0


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Read-only Omada switch port audit.")
    parser.add_argument("--json", action="store_true", help="Output audit report as JSON.")
    parser.add_argument("--site", default=None, help="Override OMADA_SITE for this run.")
    parser.add_argument("--down-only", action="store_true", help="Show only link-down ports.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(sys.argv[1:] if argv is None else argv)
    return asyncio.run(
        audit_switch_ports(site_override=args.site, down_only=args.down_only, as_json=args.json)
    )


if __name__ == "__main__":
    raise SystemExit(main())
