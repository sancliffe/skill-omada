# Changelog

## 2.0.0-diag (2026-12-27)
- Added read-only diagnostic evidence collector (`scripts/collect_diagnostics.py`) with secret redaction and confidence-ranked findings.
- Added Google Antigravity and Google Gemini workflow definitions (`workflows/triage-workflow.md`, `workflows/evidence-collection.md`).
- Added troubleshooting decision matrix and JSON evidence contract (`references/`).
- Added example report renderer (`examples/diagnostic_bundle_triage.py`) and unit tests (`tests/test_diagnostics.py`).
