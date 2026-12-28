"""Demo: Correlate sample findings/drift and render a dry-run runbook."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from correlate_incidents import correlate_signals, fixture_diag, fixture_drift  # noqa: E402
from runbook_generator import build_runbook  # noqa: E402

if __name__ == "__main__":
    corr = correlate_signals(fixture_diag(), fixture_drift())
    rb, md = build_runbook(corr)
    print(md)
    assert rb["dry_run"] is True
