"""Demo: Run preflight checks and build a bundle manifest in a temp folder."""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from bundle_manifest import build_manifest  # noqa: E402
from preflight_check import run_preflight  # noqa: E402

if __name__ == "__main__":
    pf = run_preflight({"OMADA_CONTROLLER_URL": "https://omada.home.lan:8043", "OMADA_SITE": "Lab"})
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "handoff.json"
        p.write_text(json.dumps({"schema_version": "1.0.0", "site": "Lab"}) + "\n", encoding="utf-8")
        manifest = build_manifest(Path(tmp))
    print("Preflight:", pf["status"], "Manifest valid:", manifest["valid"], "Files:", manifest["file_count"])
