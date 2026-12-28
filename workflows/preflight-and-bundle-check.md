# Workflow: Preflight Readiness & Bundle Integrity

## Inputs
- `env_file` / environment variables (`OMADA_CONTROLLER_URL`, `OMADA_SITE`, read-only mode)
- `bundle_dir`: Directory containing exported JSON/Markdown diagnostic or runbook bundles

## Steps
1. **Controller & Env Preflight**
   - Run `python3 scripts/preflight_check.py --fixture --out /tmp/preflight.json`.
   - Confirm no blocking (`fail`) checks before running live collection.
2. **Bundle Integrity & Manifest**
   - Run `python3 scripts/bundle_manifest.py --dir /tmp/handoff --out /tmp/manifest.json`.
   - Verify SHA-256 hashes and required schema fields before passing artifacts to Antigravity or Gemini.
