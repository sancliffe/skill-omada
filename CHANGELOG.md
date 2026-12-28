# Changelog

## 2.4.0-correlate-runbooks (2026-12-27)
- Added `scripts/correlate_incidents.py` to combine diagnostic findings and drift alerts into prioritized compound hypotheses.
- Added `scripts/runbook_generator.py` to produce dry-run, rollback-ready Markdown and JSON runbooks.
- Added `workflows/correlation-and-runbooks.md`, `references/correlation-rules.md`, `examples/correlation_runbook_demo.py`, and `tests/test_correlation_and_runbooks.py`.
- Updated `SKILL.md` with correlation and runbook workflow routing.
