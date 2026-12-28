#!/usr/bin/env python3
"""Read-only device firmware versions and upgrade availability."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    rows = []
    for d in await site.get_devices():
        connected = d.status_category.name == "CONNECTED"
        rows.append({"name": d.name, "type": d.type, "model": d.model, "status": d.status_category.name,
                     "firmware": d.raw_data.get("firmwareVersion", "unknown"),
                     "upgrade_available": d.need_upgrade if connected else None})
    count = sum(1 for r in rows if r["upgrade_available"])
    payload = {"device_count": len(rows), "upgrade_available_count": count, "devices": rows}
    lines = [f"{r['name']}\t{r['model']}\tstatus={r['status']}\tfw={r['firmware']}\t"
             f"update={r['upgrade_available']}" for r in rows]
    return payload, lines


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser(__doc__).parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
