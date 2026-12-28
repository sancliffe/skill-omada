#!/usr/bin/env python3
"""Read-only controller version and site count for backup planning (backup files are not inspected)."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    info = await controller.get_controller_info()
    sites = await controller.get_sites()
    payload = {"controller_version": info.controller_version, "site_count": len(sites),
               "backup_data_checked": False, "recommended_backup_cadence": "weekly_and_pre_upgrade"}
    line = f"version={info.controller_version} sites={len(sites)} backups=not-checked (verify in the Omada UI)"
    return payload, [line]


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser(__doc__).parse_args(argv)
    return run_audit(args, collect)


if __name__ == "__main__":
    raise SystemExit(main())
