#!/usr/bin/env python3
"""Read-only Omada device inventory."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    rows = [
        {"name": d.name, "type": d.type, "model": d.model, "mac": d.mac, "ip": d.ip_address,
         "status": d.status_category.name}
        for d in await site.get_devices()
    ]
    lines = [f"{r['name']}\t{r['model']}\t{r['mac']}\t{r['ip']}\t{r['status']}" for r in rows]
    return {"device_count": len(rows), "devices": rows}, ["NAME\tMODEL\tMAC\tIP\tSTATUS", *lines]


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser(__doc__)
    args = parser.parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
