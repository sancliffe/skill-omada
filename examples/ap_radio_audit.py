#!/usr/bin/env python3
"""Read-only Omada access point and radio channel audit."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    aps = []
    for device in await site.get_devices():
        if device.type != "ap":
            continue
        entry: dict[str, Any] = {"name": device.name, "mac": device.mac, "model": device.model,
                                 "status": device.status_category.name, "radios": []}
        aps.append(entry)
        if entry["status"] != "CONNECTED":
            continue
        ap = await site.get_access_point(device)
        channel_lists = await site.get_access_point_channels(ap)
        for band in ap.radio_bands:
            settings = ap.radio_settings(band)
            live = ap.radio_status(band)
            # Settings hold a 1-based index, not a channel number. Channel lists are ordered by band.
            available = channel_lists[band.value].channels if band.value < len(channel_lists) else []
            number = next((c.channel for c in available if c.index == settings.channel_index), None)
            entry["radios"].append({
                "band": band.name,
                "enabled": settings.radio_enabled,
                "configured_channel": "auto" if settings.auto_channel else number,
                "configured_width": settings.channel_width.name,
                "live_channel": live.actual_channel if live else None,
                "live_width": live.band_width if live else None,
                "interference_pct": live.interference_utilization if live else None,
            })
    lines = [f"ACCESS_POINTS: {len(aps)}"]
    for ap_row in aps:
        lines.append(f"{ap_row['name']}\t{ap_row['model']}\t{ap_row['status']}")
        lines += [
            f"  {r['band']}\tenabled={r['enabled']}\tset={r['configured_channel']}\tlive={r['live_channel']}"
            f"\twidth={r['live_width']}\tinterference={r['interference_pct']}"
            for r in ap_row["radios"]
        ]
    return {"ap_count": len(aps), "access_points": aps}, lines


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser(__doc__)
    args = parser.parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
