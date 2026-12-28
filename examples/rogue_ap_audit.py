#!/usr/bin/env python3
"""Read-only rogue AP and wireless radio inventory check for Omada SDN."""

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


async def audit_rogue_aps(site_override: str | None = None, as_json: bool = False) -> int:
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
        rogue_aps = await client.get_rogue_aps() if hasattr(client, "get_rogue_aps") else []
        devices = await client.get_devices()

    aps = [
        d for d in devices
        if str(getattr(d, "type", "")).lower() in {"ap", "eap"}
        or str(getattr(d, "model", "")).upper().startswith("EAP")
    ]
    rows: list[dict[str, Any]] = [
        {
            "ssid": getattr(ap, "ssid", None) or "<hidden>",
            "bssid": getattr(ap, "bssid", None) or getattr(ap, "mac", None) or "<no-bssid>",
            "channel": getattr(ap, "channel", None),
            "rssi": getattr(ap, "rssi", None),
        }
        for ap in rogue_aps
    ]

    payload = {
        "site": site,
        "managed_ap_count": len(aps),
        "rogue_ap_count": len(rows),
        "rogue_aps": rows,
    }
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"SITE: {site} MANAGED_APS: {len(aps)} ROGUE_APS: {len(rows)}")
        for r in rows:
            print(f"{r['bssid']}\tssid={r['ssid']}\tch={r['channel']}\trssi={r['rssi']}")
    return 0


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Read-only Omada rogue AP audit.")
    parser.add_argument("--json", action="store_true", help="Output report as JSON.")
    parser.add_argument("--site", default=None, help="Override OMADA_SITE for this run.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(sys.argv[1:] if argv is None else argv)
    return asyncio.run(audit_rogue_aps(site_override=args.site, as_json=args.json))


if __name__ == "__main__":
    raise SystemExit(main())
