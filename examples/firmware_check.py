#!/usr/bin/env python3
"""Read-only firmware and controller release-channel check for Omada SDN."""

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


async def check_firmware(
    site_override: str | None = None,
    channel: int = 0,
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
        controller_info: Any = None
        if hasattr(client, "get_controller_info"):
            controller_info = await client.get_controller_info()

    rows = []
    for d in devices:
        fw_upgrade = bool(getattr(d, "firmware_update_available", False) or getattr(d, "need_upgrade", False))
        rows.append({
            "name": str(getattr(d, "name", None) or "<unnamed>"),
            "model": str(getattr(d, "model", None) or "<unknown>"),
            "firmware": str(getattr(d, "firmware_version", None) or getattr(d, "fw_version", None) or "<unknown>"),
            "update_available": fw_upgrade,
        })

    payload = {
        "site": site,
        "channel": channel,
        "controller_info_available": controller_info is not None,
        "device_count": len(rows),
        "updates_available": sum(1 for r in rows if r["update_available"]),
        "devices": rows,
    }
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"SITE: {site} CHANNEL: {channel} UPDATES_AVAILABLE: {payload['updates_available']}/{len(rows)}")
        for r in rows:
            print(f"{r['name']}\t{r['model']}\tfw={r['firmware']}\tupdate={r['update_available']}")
    return 0


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Read-only Omada firmware status check.")
    parser.add_argument("--json", action="store_true", help="Output report as JSON.")
    parser.add_argument("--site", default=None, help="Override OMADA_SITE for this run.")
    parser.add_argument("--channel", type=int, default=0, help="Firmware release channel (default: 0).")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(sys.argv[1:] if argv is None else argv)
    return asyncio.run(check_firmware(site_override=args.site, channel=args.channel, as_json=args.json))


if __name__ == "__main__":
    raise SystemExit(main())
