# Changelog

## Unreleased (DHCP Audit, Shared Helpers, Tests & Bug Check)

- Added `examples/_common.py` to centralize environment parsing, `OmadaSiteClient` construction, and `--json`/`--site` CLI flags.
- Added `examples/dhcp_audit.py` (`--json`, `--site`) for read-only DHCP reservation and LAN subnet reporting.
- Added `tests/test_examples.py` for AST compile validation and `--help` contract checks.
- Audited all existing example scripts for syntax errors and cleaned `.gitignore` (removing Markdown fence wrappers).
- Updated `SKILL.md` and `README.md`.
