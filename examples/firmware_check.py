#!/usr/bin/env python3
"""Read-only Omada device and controller firmware check."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import build_arg_parser, run_audit  # noqa: E402
from _common import OmadaClientException  # noqa: E402


def _collector(channel: int | None):
    async def collect(site: Any, controller: Any) -> tuple[dict[str, Any], list[str]]:
        rows = [
            {"name": d.name, "model": d.model, "status": d.status_category.name,
             "firmware": d.raw_data.get("firmwareVersion", "<unknown>"), "update_available": d.need_upgrade}
            for d in await site.get_devices()
        ]
        info: dict[str, Any] = {}
        try:
            update = (await controller.check_firmware_updates(channel=channel)).update
            if update is not None:
                info = {"current": update.current_version, "latest": update.latest_version,
                        "update_available": update.upgrade}
            else:
                info = {"error": "controller reported no update information"}
        except (ValueError, KeyError, OmadaClientException) as err:
            info = {"error": str(err)}
        count = sum(r["update_available"] for r in rows)
        payload = {"channel": channel, "controller": info, "updates_available": count, "devices": rows}
        lines = [f"{r['name']}\t{r['model']}\t{r['status']}\tfw={r['firmware']}\tupdate={r['update_available']}" for r in rows]
        return payload, [f"CONTROLLER: {info}", f"DEVICE_UPDATES: {count}/{len(rows)}", *lines]

    return collect


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser(__doc__)
    parser.add_argument("--channel", type=int, default=None,
                        help="Controller release channel, Omada 6.3+ only (default: the configured one).")
    args = parser.parse_args(argv)
    return run_audit(args, _collector(args.channel))


if __name__ == "__main__":
    raise SystemExit(main())
