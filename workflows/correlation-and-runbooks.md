# Workflow: Cross-Layer Correlation & Reversible Runbooks

## Inputs
- `diag_bundle`: Path to a diagnostic JSON bundle (or `--fixture`)
- `drift_bundle`: Optional path to a `drift_guard.py` JSON output
- `out_dir`: Directory for correlation and runbook artifacts

## Steps
1. **Correlate Signals**
   - Run `python3 scripts/correlate_incidents.py --fixture --out /tmp/correlated.json`.
   - Combine diagnostic findings and drift alerts to surface compound root causes (for example, PoE power stress driving AP disconnects and DHCP churn).
2. **Synthesize Reversible Runbook**
   - Run `python3 scripts/runbook_generator.py --input /tmp/correlated.json --out-dir /tmp/runbook`.
3. **Approval Gate**
   - Confirm each pre-check, dry-run step, and rollback command with the operator before applying controller changes.
