#!/usr/bin/env python3
"""Read-only Omada SSID security, guest isolation, and band summary."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit, safe_attr  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    ssids: list[dict[str, Any]] = []
    get_ssids = getattr(site, "get_wireless_networks", None) or getattr(site, "get_ssids", None)
    if callable(get_ssids):
        for net in await get_ssids() or []:
            security = str(safe_attr(net, "security", "auth_mode", "encryption", default="unknown"))
            guest = bool(safe_attr(net, "guest_network", "is_guest", default=False))
            isolation = bool(safe_attr(net, "client_isolation", "isolation", default=False))
            open_auth = security.lower() in {"open", "none", ""}
            ssids.append({
                "name": str(safe_attr(net, "name", "ssid", default="<unnamed>")),
                "security": security,
                "guest": guest,
                "client_isolation": isolation,
                "open_risk": open_auth,
            })

    open_count = sum(1 for s in ssids if s["open_risk"])
    guest_without_isolation = sum(1 for s in ssids if s["guest"] and not s["client_isolation"])
    payload = {
        "ssid_count": len(ssids),
        "open_ssid_count": open_count,
        "guest_without_isolation_count": guest_without_isolation,
        "ssids": ssids,
    }
    lines = [
        f"{s['name']}\tsec={s['security']}\tguest={s['guest']}\tiso={s['client_isolation']}\topen_risk={s['open_risk']}"
        for s in ssids
    ]
    return payload, lines


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser("Audit Omada SSID encryption, guest isolation, and open-auth risks (read-only).")
    args = parser.parse_args(argv)
    return run_audit(collect, site_override=args.site, as_json=args.json)


if __name__ == "__main__":
    raise SystemExit(main())
