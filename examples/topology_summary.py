#!/usr/bin/env python3
"""Read-only Omada topology, device, and client count summary."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    devices = await site.get_devices()
    clients = [c async for c in site.get_connected_clients()]
    topology = await site.get_topology()
    summary = {"device_count": len(devices), "client_count": len(clients),
               "topology_root_count": len(topology.roots)}
    return summary, [f"{k.upper()}: {v}" for k, v in summary.items()]


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser(__doc__)
    args = parser.parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
