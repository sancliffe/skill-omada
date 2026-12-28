#!/usr/bin/env python3
"""Read-only Omada firmware inventory and upgrade-readiness summary."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit, safe_attr, status_name  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    devices = await site.get_devices()
    rows: list[dict[str, Any]] = []
    upgradeable = 0

    for dev in devices:
        fw_ver = str(safe_attr(dev, "firmware", "fw_version", "version", default="unknown"))
        has_update = bool(safe_attr(dev, "fw_update", "has_update", "upgrade_available", default=False))
        if has_update:
            upgradeable += 1
        rows.append({
            "name": str(safe_attr(dev, "name", default="<unnamed>")),
            "type": str(safe_attr(dev, "type", default="unknown")),
            "model": str(safe_attr(dev, "model", default="unknown")),
            "status": status_name(dev, "status_category", "UNKNOWN"),
            "firmware": fw_ver,
            "upgrade_available": has_update,
        })

    payload = {
        "device_count": len(rows),
        "upgrade_available_count": upgradeable,
        "devices": rows,
    }
    lines = [
        f"{r['name']}\t{r['type']}\t{r['model']}\tstatus={r['status']}\tfw={r['firmware']}\tupdate={r['upgrade_available']}"
        for r in rows
    ]
    return payload, lines


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser("Summarize Omada device firmware versions and update availability (read-only).")
    args = parser.parse_args(argv)
    return run_audit(collect, site_override=args.site, as_json=args.json)


if __name__ == "__main__":
    raise SystemExit(main())
