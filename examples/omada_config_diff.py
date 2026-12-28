#!/usr/bin/env python3
"""Offline JSON snapshot diff helper for Omada read-only audit outputs."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def compute_diff(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    keys = sorted(set(before.keys()) | set(after.keys()))
    added = [k for k in keys if k not in before]
    removed = [k for k in keys if k not in after]
    changed = {}
    for k in keys:
        if k in before and k in after and before[k] != after[k]:
            changed[k] = {"before": before[k], "after": after[k]}
    return {
        "ok": True,
        "added_keys": added,
        "removed_keys": removed,
        "changed": changed,
        "has_changes": bool(added or removed or changed),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compare two Omada JSON audit snapshots offline.")
    parser.add_argument("before", type=Path, help="Path to earlier JSON snapshot.")
    parser.add_argument("after", type=Path, help="Path to later JSON snapshot.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = parser.parse_args(argv)

    before = json.loads(args.before.read_text(encoding="utf-8"))
    after = json.loads(args.after.read_text(encoding="utf-8"))
    result = compute_diff(before, after)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"has_changes={result['has_changes']} added={len(result['added_keys'])} removed={len(result['removed_keys'])} changed={len(result['changed'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
