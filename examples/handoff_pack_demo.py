"""Demo: Build a sanitized handoff pack from sample data."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from export_handoff_pack import build_handoff_pack  # noqa: E402

if __name__ == "__main__":
    sample = {
        "summary": "SAMPLE DATA: branch WAN loss spike", "mode": "fixture",
        "api_token": "should-not-appear",
        "findings": ["WAN-001: 4.8% packet loss on WAN1"],
    }
    pack, md = build_handoff_pack("Branch-01", sample)
    print(md)
    assert "should-not-appear" not in str(pack)
