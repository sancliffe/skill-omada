#!/usr/bin/env python3
"""List TP-Link Omada SDN controller devices using tplink-omada-client."""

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


def _device_row(device: Any) -> dict[str, str]:
    return {
        "name": str(getattr(device, "name", None) or getattr(device, "device_name", None) or "<unnamed>"),
        "model": str(getattr(device, "model", None) or "<unknown-model>"),
        "mac": str(getattr(device, "mac", None) or "<no-mac>"),
        "ip": str(getattr(device, "ip", None) or "<no-ip>"),
        "status": str(getattr(device, "status", None) or getattr(device, "state", None) or "<unknown>"),
    }


async def list_devices(site_override: str | None = None, as_json: bool = False) -> int:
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

    rows = [_device_row(d) for d in devices]
    if as_json:
        print(json.dumps(rows, indent=2))
    else:
        print("NAME\tMODEL\tMAC\tIP\tSTATUS")
        for r in rows:
            print(f"{r['name']}\t{r['model']}\t{r['mac']}\t{r['ip']}\t{r['status']}")
    return 0


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="List TP-Link Omada SDN controller devices.")
    parser.add_argument("--json", action="store_true", help="Output device inventory as JSON.")
    parser.add_argument("--site", default=None, help="Override OMADA_SITE for this run.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(sys.argv[1:] if argv is None else argv)
    return asyncio.run(list_devices(site_override=args.site, as_json=args.json))


if __name__ == "__main__":
    raise SystemExit(main())
