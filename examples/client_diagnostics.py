#!/usr/bin/env python3
"""Read-only client diagnostics for TP-Link Omada SDN sites."""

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


def _client_row(client: Any) -> dict[str, Any]:
    return {
        "name": str(getattr(client, "name", None) or getattr(client, "host_name", None) or "<unnamed>"),
        "mac": str(getattr(client, "mac", None) or "<no-mac>"),
        "ip": str(getattr(client, "ip", None) or "<no-ip>"),
        "wireless": bool(getattr(client, "wireless", False)),
        "ssid": getattr(client, "ssid", None),
    }


async def inspect_clients(
    site_override: str | None = None,
    wireless_only: bool = False,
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
        clients = await client.get_clients() if hasattr(client, "get_clients") else []
        known = await client.get_known_clients() if hasattr(client, "get_known_clients") else []

    rows = [_client_row(c) for c in clients]
    if wireless_only:
        rows = [r for r in rows if r["wireless"]]

    payload = {
        "site": site,
        "active_clients": len(rows),
        "known_clients_total": len(known),
        "wireless_only": wireless_only,
        "clients": rows,
    }
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"SITE: {site} (clients: {len(rows)}, known: {len(known)})")
        for r in rows:
            print(f"{r['name']}\t{r['mac']}\t{r['ip']}\twireless={r['wireless']}\tssid={r['ssid']}")
    return 0


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Read-only Omada client diagnostics.")
    parser.add_argument("--json", action="store_true", help="Output client report as JSON.")
    parser.add_argument("--site", default=None, help="Override OMADA_SITE for this run.")
    parser.add_argument("--wireless-only", action="store_true", help="Filter to wireless clients.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(sys.argv[1:] if argv is None else argv)
    return asyncio.run(
        inspect_clients(
            site_override=args.site,
            wireless_only=args.wireless_only,
            as_json=args.json,
        )
    )


if __name__ == "__main__":
    raise SystemExit(main())
