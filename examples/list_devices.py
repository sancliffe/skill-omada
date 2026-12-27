#!/usr/bin/env python3
"""List TP-Link Omada SDN controller devices using tplink-omada-client."""

from __future__ import annotations

import asyncio
import os
import sys
from typing import Any

from tplink_omada_client import OmadaSiteClient


def _env_bool(name: str, default: bool = True) -> bool:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _format_device(device: Any) -> str:
    name = getattr(device, "name", None) or getattr(device, "device_name", None) or "<unnamed>"
    model = getattr(device, "model", None) or "<unknown-model>"
    mac = getattr(device, "mac", None) or "<no-mac>"
    ip = getattr(device, "ip", None) or "<no-ip>"
    status = getattr(device, "status", None) or getattr(device, "state", None) or "<unknown>"
    return f"{name}\t{model}\t{mac}\t{ip}\t{status}"


async def list_devices() -> int:
    missing = [k for k in ("OMADA_URL", "OMADA_USERNAME", "OMADA_PASSWORD") if not os.environ.get(k)]
    if missing:
        print(f"Missing required environment variables: {', '.join(missing)}", file=sys.stderr)
        return 2

    url = os.environ["OMADA_URL"].strip()
    username = os.environ["OMADA_USERNAME"]
    password = os.environ["OMADA_PASSWORD"]
    site = os.environ.get("OMADA_SITE", "Default").strip() or "Default"
    verify_ssl = _env_bool("OMADA_VERIFY_SSL", default=True)

    async with OmadaSiteClient(
        url=url,
        username=username,
        password=password,
        site=site,
        verify_ssl=verify_ssl,
    ) as client:
        devices = await client.get_devices()

    print("NAME\tMODEL\tMAC\tIP\tSTATUS")
    for device in devices:
        print(_format_device(device))
    return 0


def main() -> int:
    return asyncio.run(list_devices())


if __name__ == "__main__":
    raise SystemExit(main())
