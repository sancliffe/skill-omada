#!/usr/bin/env python3
"""Read-only rogue AP and wireless radio inventory check for Omada SDN."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit, safe_attr  # noqa: E402




def _rogue_row(entry: Any) -> dict[str, Any]:
    return {
        "ssid": str(safe_attr(entry, "ssid", "name", default="<hidden>")),
        "bssid": str(safe_attr(entry, "bssid", "mac", default="<no-bssid>")),
        "channel": safe_attr(entry, "channel", default=None),
        "rssi": safe_attr(entry, "rssi", "signal", default=None),
        "status": str(safe_attr(entry, "status", "type", "attack_status", default="unknown")),
    }


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    rogues: list[dict[str, Any]] = []
    for method_name in ("get_rogue_aps", "get_detected_aps", "get_known_aps"):
        fn = getattr(site, method_name, None)
        if callable(fn):
            entries = await fn()
            for item in entries or []:
                rogues.append(_rogue_row(item))
            break
    payload = {"rogue_ap_count": len(rogues), "rogue_aps": rogues}
    lines = [
        f"{r['ssid']}\t{r['bssid']}\tch={r['channel']}\trssi={r['rssi']}\tstatus={r['status']}"
        for r in rogues
    ]
    return payload, lines


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser("Audit rogue/neighbor APs on an Omada site (read-only).")
    args = parser.parse_args(argv)
    return run_audit(collect, site_override=args.site, as_json=args.json)


if __name__ == "__main__":
    raise SystemExit(main())
