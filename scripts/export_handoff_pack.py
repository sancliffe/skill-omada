#!/usr/bin/env python3
"""Export a sanitized Markdown + JSON handoff pack for Antigravity and Gemini."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SENSITIVE_KEYS = {
    "password",
    "secret",
    "token",
    "cookie",
    "psk",
    "key",
    "authorization",
    "api_key",
}


def redact_obj(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            k: ("[REDACTED]" if any(s in k.lower() for s in SENSITIVE_KEYS) else redact_obj(v))
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [redact_obj(item) for item in value]
    return value


def build_handoff_pack(site: str, source_data: dict[str, Any]) -> tuple[dict[str, Any], str]:
    sanitized = redact_obj(source_data)
    pack = {
        "schema_version": "1.0.0",
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "site": site,
        "read_only": True,
        "summary": sanitized.get("summary", "Omada read-only diagnostic & readiness handoff"),
        "findings": sanitized.get("findings", []),
        "next_commands": [
            f"python3 scripts/collect_diagnostics.py --site {site} --symptom general --out /tmp/omada_diag.json",
            f"python3 scripts/site_onboarding.py --site {site} --mode discover --out /tmp/omada_site.json",
        ],
    }
    md_lines = [
        f"# Omada Handoff Pack — {site}",
        f"- Exported: `{pack['exported_at']}`",
        f"- Read-Only Guardrail: `true`",
        "",
        "## Findings",
    ]
    if pack["findings"]:
        for f in pack["findings"]:
            md_lines.append(f"- {f}")
    else:
        md_lines.append("- No findings attached; run collector for live evidence.")
    md_lines.extend(["", "## Suggested Next Commands"])
    for cmd in pack["next_commands"]:
        md_lines.append(f"- `{cmd}`")
    return pack, "\n".join(md_lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export sanitized Omada handoff pack")
    parser.add_argument("--site", default="Default")
    parser.add_argument("--input", type=Path)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args(argv)

    source_data = json.loads(args.input.read_text(encoding="utf-8")) if args.input else {}
    pack, md = build_handoff_pack(args.site, source_data)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "handoff.json").write_text(json.dumps(pack, indent=2) + "\n", encoding="utf-8")
    (args.out_dir / "handoff.md").write_text(md, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
