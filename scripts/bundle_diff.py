#!/usr/bin/env python3
"""Compare two Omada diagnostic bundles to verify whether troubleshooting decisions helped."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def _flatten_metrics(checks: dict[str, Any], prefix: str = "") -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in (checks or {}).items():
        key = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            out.update(_flatten_metrics(v, key))
        elif isinstance(v, (int, float, bool)):
            out[key] = v
    return out


def diff_bundles(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    b_metrics = _flatten_metrics(before.get("checks", {}))
    a_metrics = _flatten_metrics(after.get("checks", {}))
    metric_deltas: dict[str, dict[str, Any]] = {}

    for key in sorted(set(b_metrics) | set(a_metrics)):
        bv = b_metrics.get(key)
        av = a_metrics.get(key)
        if bv != av:
            entry: dict[str, Any] = {"before": bv, "after": av}
            if isinstance(bv, (int, float)) and isinstance(av, (int, float)) and not isinstance(bv, bool) and not isinstance(av, bool):
                entry["delta"] = round(av - bv, 4)
            metric_deltas[key] = entry

    before_ids = {f.get("id") for f in before.get("findings", []) if f.get("id")}
    after_ids = {f.get("id") for f in after.get("findings", []) if f.get("id")}

    return {
        "site": after.get("site") or before.get("site") or "Default",
        "resolved_findings": sorted(before_ids - after_ids),
        "new_findings": sorted(after_ids - before_ids),
        "persistent_findings": sorted(before_ids & after_ids),
        "metric_deltas": metric_deltas,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Diff two Omada diagnostic bundles")
    parser.add_argument("before", type=Path, help="Baseline diagnostic JSON bundle")
    parser.add_argument("after", type=Path, help="Post-check diagnostic JSON bundle")
    parser.add_argument("--out", type=Path, help="Optional output JSON path")
    args = parser.parse_args(argv)

    before_data = json.loads(args.before.read_text(encoding="utf-8"))
    after_data = json.loads(args.after.read_text(encoding="utf-8"))
    summary = diff_bundles(before_data, after_data)
    payload = json.dumps(summary, indent=2)
    if args.out:
        args.out.write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
