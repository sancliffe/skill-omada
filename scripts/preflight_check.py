#!/usr/bin/env python3
"""Read-only preflight checks for Omada skill execution in Antigravity and Gemini."""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


def run_preflight(env: dict[str, str]) -> dict[str, Any]:
    checks: list[dict[str, str]] = []

    url = (env.get("OMADA_CONTROLLER_URL") or "").strip()
    if not url:
        checks.append({
            "id": "PRE-URL-01",
            "status": "warn",
            "detail": "OMADA_CONTROLLER_URL is not set; fixture/offline mode only",
        })
    else:
        parsed = urlparse(url)
        if parsed.scheme == "https" and parsed.netloc:
            checks.append({
                "id": "PRE-URL-01",
                "status": "pass",
                "detail": f"HTTPS controller endpoint configured ({parsed.netloc})",
            })
        else:
            checks.append({
                "id": "PRE-URL-01",
                "status": "fail",
                "detail": "OMADA_CONTROLLER_URL must use https:// with a valid host",
            })

    insecure = (env.get("OMADA_INSECURE_SKIP_VERIFY") or "").strip().lower() in {"1", "true", "yes"}
    if insecure:
        checks.append({
            "id": "PRE-TLS-01",
            "status": "warn",
            "detail": "TLS certificate verification is disabled; enable CA trust for production",
        })
    else:
        checks.append({
            "id": "PRE-TLS-01",
            "status": "pass",
            "detail": "TLS certificate verification is enabled",
        })

    site = (env.get("OMADA_SITE") or "Default").strip()
    checks.append({
        "id": "PRE-SITE-01",
        "status": "pass",
        "detail": f"Target site resolved to '{site}'",
    })

    if any(c["status"] == "fail" for c in checks):
        overall = "fail"
    elif any(c["status"] == "warn" for c in checks):
        overall = "warn"
    else:
        overall = "pass"

    return {
        "schema_version": "1.0.0",
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "read_only_enforced": True,
        "status": overall,
        "checks": checks,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Preflight checks for Omada skill")
    parser.add_argument("--fixture", action="store_true", help="Use deterministic sample env")
    parser.add_argument("--out", type=Path, help="Optional JSON output path")
    args = parser.parse_args(argv)

    env = (
        {"OMADA_CONTROLLER_URL": "https://omada.home.lan:8043", "OMADA_SITE": "Steanlabs"}
        if args.fixture
        else dict(os.environ)
    )
    result = run_preflight(env)
    encoded = json.dumps(result, indent=2)
    if args.out:
        args.out.write_text(encoded + "\n", encoding="utf-8")
    else:
        print(encoded)
    return 1 if result["status"] == "fail" else 0


if __name__ == "__main__":
    sys.exit(main())
