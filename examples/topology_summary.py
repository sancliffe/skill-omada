#!/usr/bin/env python3
"""Summarize TP-Link Omada SDN controller topology and client counts."""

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


async def summarize_topology(site_override: str | None = None, as_json: bool = False) -> int:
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
        clients = await client.get_clients() if hasattr(client, "get_clients") else []
        topology: Any = await client.get_topology() if hasattr(client, "get_topology") else None

    summary = {
        "site": site,
        "device_count": len(devices),
        "client_count": len(clients),
        "topology_available": topology is not None,
    }
    if as_json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"SITE: {summary['site']}")
        print(f"DEVICES: {summary['device_count']}")
        print(f"CLIENTS: {summary['client_count']}")
        print(f"TOPOLOGY_AVAILABLE: {summary['topology_available']}")
    return 0


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Summarize Omada site topology and client counts.")
    parser.add_argument("--json", action="store_true", help="Output summary as JSON.")
    parser.add_argument("--site", default=None, help="Override OMADA_SITE for this run.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(sys.argv[1:] if argv is None else argv)
    return asyncio.run(summarize_topology(site_override=args.site, as_json=args.json))


if __name__ == "__main__":
    raise SystemExit(main())
