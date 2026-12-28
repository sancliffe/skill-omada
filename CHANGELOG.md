# Changelog

## Unreleased (AP Radio Audit, Validator & Import Bugfix)

- Fixed `examples/dhcp_audit.py` to add a `sys.path` fallback for `_common` when run directly outside `examples/`.
- Added `examples/ap_radio_audit.py` (`--json`, `--site`) for read-only AP and radio channel auditing.
- Added `scripts/validate_skill.py` for offline frontmatter, `.gitignore`, required-file, and AST syntax validation.
- Expanded `tests/test_examples.py` to execute `scripts/validate_skill.py`.
- Updated `SKILL.md` and `README.md`.
