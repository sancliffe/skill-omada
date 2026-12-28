#!/usr/bin/env python3
"""Read-only Omada controller backup and retention readiness audit."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402


async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
    info = await controller.get_controller_info() if hasattr(controller, "get_controller_info") else None
    version = getattr(info, "controller_version", None) or getattr(info, "version", "unknown")
    sites = await controller.get_sites() if hasattr(controller, "get_sites") else []
    site_count = len(sites) if sites is not None else 0

    checks = {
        "controller_reachable": info is not None,
        "controller_version": str(version),
        "site_count": site_count,
        "recommended_backup_cadence": "weekly_and_pre_upgrade",
    }
    lines = [
        f"reachable={checks['controller_reachable']} version={checks['controller_version']} "
        f"sites={checks['site_count']} cadence={checks['recommended_backup_cadence']}"
    ]
    return checks, lines


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser("Check Omada controller backup readiness metadata (read-only).")
    args = parser.parse_args(argv)
    return run_audit(collect, site_override=args.site, as_json=args.json)


if __name__ == "__main__":
    raise SystemExit(main())
