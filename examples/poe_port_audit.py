#!/usr/bin/env python3
"""Read-only PoE and switch inventory audit for TP-Link Omada SDN sites."""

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


def _switch_row(device: Any) -> dict[str, Any]:
    return {
        "name": str(getattr(device, "name", None) or getattr(device, "device_name", None) or "<unnamed>"),
        "model": str(getattr(device, "model", None) or "<unknown-model>"),
        "mac": str(getattr(device, "mac", None) or "<no-mac>"),
        "type": str(getattr(device, "type", None) or "<unknown>"),
        "poe_power_w": getattr(device, "poe_power", None),
    }


async def audit_poe(site_override: str | None = None, as_json: bool = False) -> int:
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
        _switch_row(d)
        for d in devices
        if str(getattr(d, "type", "")).lower() in {"switch", "gateway"}
        or "switch" in str(getattr(d, "model", "")).lower()
    ]

    payload = {
        "site": site,
        "total_devices": len(devices),
        "switch_or_gateway_count": len(switches),
        "devices": switches,
    }
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"SITE: {site} (switches/gateways: {len(switches)}/{len(devices)})")
        for row in switches:
            print(f"{row['name']}\t{row['model']}\t{row['mac']}\tpoe_w={row['poe_power_w']}")
    return 0


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Read-only Omada switch and PoE audit.")
    parser.add_argument("--json", action="store_true", help="Output audit report as JSON.")
    parser.add_argument("--site", default=None, help="Override OMADA_SITE for this run.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(sys.argv[1:] if argv is None else argv)
    return asyncio.run(audit_poe(site_override=args.site, as_json=args.json))


if __name__ == "__main__":
    raise SystemExit(main())
