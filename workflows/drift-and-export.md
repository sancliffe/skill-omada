# Workflow: Drift Detection & Agent Handoff Pack

## Inputs
- `baseline_path`: Path to reference site/diagnostic JSON snapshot
- `current_path`: Path to current site/diagnostic JSON snapshot (or `--fixture`)
- `policy_path`: Optional JSON threshold policy
- `out_dir`: Directory for exported handoff artifacts

## Steps
1. **Drift Evaluation**
   - Run `python3 scripts/drift_guard.py --baseline <baseline.json> --current <current.json> --out /tmp/drift.json`.
   - Exit code `0` means no drift breaches; `1` means warning/critical drift detected.
2. **Handoff Pack Export**
   - Run `python3 scripts/export_handoff_pack.py --site <site> --out-dir /tmp/handoff` to generate a sanitized `handoff.md` and `handoff.json` for Antigravity/Gemini review.
3. **Decision Gate**
   - Review critical drift alerts and rollback steps before approving controller changes.
