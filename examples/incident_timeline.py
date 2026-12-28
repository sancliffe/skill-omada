#!/usr/bin/env python3
"""Offline: cut a saved log export (CSV, or a JSON list) to a window around an incident and tag each row."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

CATEGORIES = {
    "wan": r"\bwan\b|failover|pppoe|internet",
    "dhcp": r"\bdhcp\b",
    "vpn": r"\bvpn\b|ipsec|wireguard",
    "wireless": r"roam|associat|\bssid\b|radar|\bdfs\b",
    "security": r"\bacl\b|\bids\b|\bips\b|attack|block",
    "device": r"disconnect|reboot|isolat|adopt|offline",
}


def parse_time(value: Any) -> datetime:
    """ISO 8601, or epoch seconds/milliseconds. Times without an offset are read as UTC."""
    text = str(value).strip()
    if re.fullmatch(r"\d+(\.\d+)?", text):
        number = float(text)
        return datetime.fromtimestamp(number / 1000 if number > 1e11 else number, timezone.utc)
    when = datetime.fromisoformat(text)
    return when if when.tzinfo else when.replace(tzinfo=timezone.utc)


def categorize(row: dict[str, Any]) -> list[str]:
    text = " ".join(str(v) for v in row.values()).lower()
    return [name for name, pattern in CATEGORIES.items() if re.search(pattern, text)] or ["other"]


def build_timeline(rows: list[dict[str, Any]], time_field: str, at: datetime, window: int) -> dict[str, Any]:
    selected, skipped = [], 0
    for row in rows:
        try:
            when = parse_time(row[time_field])
        except (KeyError, TypeError, ValueError, OverflowError):
            skipped += 1
            continue
        if abs(when - at) <= timedelta(minutes=window):
            selected.append({"time": when.isoformat(), "categories": categorize(row), "record": row})
    selected.sort(key=lambda e: parse_time(e["time"]))
    return {"event_count": len(selected), "unparsed_rows": skipped, "events": selected}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path, help="CSV file, or JSON file holding a list of objects.")
    parser.add_argument("--at", required=True, type=parse_time, help="Incident time, ISO 8601 with offset.")
    parser.add_argument("--time-field", required=True, help="Column or key holding the timestamp.")
    parser.add_argument("--window-minutes", type=int, default=15)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        with args.export.open(encoding="utf-8-sig", newline="") as handle:
            rows = json.load(handle) if args.export.suffix.lower() == ".json" else list(csv.DictReader(handle))
        if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
            raise ValueError("expected a list of records")
    except (OSError, ValueError) as err:
        print(f"Cannot read export: {err}", file=sys.stderr)
        return 2
    report = build_timeline(rows, args.time_field, args.at, args.window_minutes)
    if rows and report["unparsed_rows"] == len(rows):
        print(f"No row had a readable '{args.time_field}' timestamp.", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"events={report['event_count']} unparsed={report['unparsed_rows']}")
        for e in report["events"]:
            print(f"{e['time']}\t{','.join(e['categories'])}\t{e['record']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
