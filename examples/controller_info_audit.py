#!/usr/bin/env python3
"""Read-only controller version, TLS verification setting, and inventory counts."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, env_bool, run_audit  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    info = await controller.get_controller_info()
    devices = await site.get_devices()
    clients = len([c async for c in site.get_connected_clients()])
    payload = {"verify_ssl": env_bool("OMADA_VERIFY_SSL"), "device_count": len(devices),
               "connected_client_count": clients,
               "controller": {"version": info.controller_version, "api_version": info.api_version}}
    line = (f"version={info.controller_version} devices={len(devices)} clients={clients} "
            f"verify_ssl={payload['verify_ssl']}")
    return payload, [line]


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser(__doc__).parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
