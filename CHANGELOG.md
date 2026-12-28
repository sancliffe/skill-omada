# Changelog

## 2.4.0 (Live Evidence and Installer)
- `collect_diagnostics.py` now reads the controller. It previously returned sample data unless `--input` was given, including findings that looked real.
- `site_onboarding.py` needs `--input` or `--fixture`, and no longer reports gaps for absent fields.
- `drift_guard.py` returns `incomplete` (exit 3) when metrics are missing instead of `ok`.
- Added `scripts/install.py`, `scripts/_redact.py` and `references/agent-workflow.md` (replaces `workflows/`).
- Fixed two scripts that crashed on import, and `.gitignore`.
- Removed `rogue_ap_audit.py` and `ssid_band_audit.py`, which had returned with their earlier faults.
- Renamed the skill back to `omada-controller` to match its folder, and restored the script index in `SKILL.md` and `README.md`.

## 2.3.0-guardrails-export (2026-12-27)
- Added `scripts/drift_guard.py` for threshold-based baseline drift detection and CI/agent exit gating.
- Added `scripts/export_handoff_pack.py` to export redacted Markdown + JSON handoff packs for Antigravity and Gemini.
- Added `workflows/drift-and-export.md`, `references/drift-policy-contract.md`, `examples/handoff_pack_demo.py`, and `tests/test_drift_and_export.py`.
- Updated `SKILL.md` with drift and handoff pack metadata.
