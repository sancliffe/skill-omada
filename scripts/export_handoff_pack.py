#!/usr/bin/env python3
"""Export a sanitized Markdown + JSON handoff pack for Antigravity and Gemini."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _redact import redact_obj  # noqa: E402

def build_handoff_pack(site: str, source_data: dict[str, Any]) -> tuple[dict[str, Any], str]:
    sanitized = redact_obj(source_data)
    pack = {
        "schema_version": "1.0.0",
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "site": site,
        "read_only": True,
        "summary": sanitized.get("summary", "Omada read-only diagnostic & readiness handoff"),
        "findings": sanitized.get("findings", []),
        "not_checked": sanitized.get("not_checked", []),
        "evidence_mode": sanitized.get("mode", "not stated"),
        "next_commands": [
            f"python3 scripts/collect_diagnostics.py --site '{site}' --out omada_now.json",
            "python3 scripts/bundle_diff.py omada_before.json omada_now.json",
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
            if isinstance(f, dict):
                f = f"[{f.get('severity')}] {f.get('id')}: {f.get('title')} ({f.get('evidence')}). {f.get('recommended_action')}"
            md_lines.append(f"- {f}")
    else:
        md_lines.append("- No findings attached; run collector for live evidence.")
    md_lines.extend(["", f"## Not Checked (evidence mode: {pack['evidence_mode']})"])
    md_lines.extend(f"- {item}" for item in pack["not_checked"] or ["Not stated by the source"])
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
