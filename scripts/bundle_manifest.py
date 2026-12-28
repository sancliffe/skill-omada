#!/usr/bin/env python3
"""Generate SHA-256 checksum manifests and validate JSON bundles for agent handoffs."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def build_manifest(bundle_dir: Path) -> dict[str, Any]:
    entries: list[dict[str, Any]] = []
    schema_errors: list[str] = []

    if bundle_dir.exists():
        for path in sorted(bundle_dir.rglob("*")):
            if not path.is_file():
                continue
            data = path.read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            rel = path.relative_to(bundle_dir).as_posix()
            entries.append({"path": rel, "bytes": len(data), "sha256": digest})

            if path.suffix == ".json":
                try:
                    parsed = json.loads(data.decode("utf-8"))
                    if not isinstance(parsed, dict) or "schema_version" not in parsed:
                        schema_errors.append(f"{rel}: missing dict 'schema_version'")
                except Exception as exc:
                    schema_errors.append(f"{rel}: invalid JSON ({exc})")

    return {
        "schema_version": "1.0.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "bundle_dir": str(bundle_dir),
        "file_count": len(entries),
        "schema_errors": schema_errors,
        "valid": len(schema_errors) == 0,
        "files": entries,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build SHA-256 bundle manifest")
    parser.add_argument("--dir", type=Path, required=True, help="Bundle directory")
    parser.add_argument("--out", type=Path, help="Optional JSON output path")
    args = parser.parse_args(argv)

    manifest = build_manifest(args.dir)
    encoded = json.dumps(manifest, indent=2)
    if args.out:
        args.out.write_text(encoded + "\n", encoding="utf-8")
    else:
        print(encoded)
    return 0 if manifest["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
