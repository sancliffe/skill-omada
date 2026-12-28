# Agent Workflow

Run from the skill folder. All steps are read-only.

1. **Collect:** `python3 scripts/collect_diagnostics.py --site <site> --symptom <symptom> --out before.json`
   - Symptoms: `general`, `wan_loss`, `roaming_drop`, `offline_ap`, `poe_overload`, `dhcp_exhaustion`.
   - Add `--poe-budget SWITCH=WATTS` from the datasheet to assess PoE.
   - Use `--fixture` only for demos. Never present its output as the user's network.
2. **Read** `findings` and `not_checked` together. A missing finding says nothing about a metric that was not checked.
3. **Narrow down** with the matching script in `diagnostics.md` or `troubleshooting-matrix.md`.
4. **Propose** one reversible step and get approval before any change.
5. **Verify:** collect `after.json`, then `python3 scripts/bundle_diff.py before.json after.json`.
6. **Hand off:** `python3 scripts/export_handoff_pack.py --site <site> --input after.json --out-dir handoff`

Optional: `drift_guard.py --baseline before.json --current after.json` exits 0 (within thresholds), 1 (breach) or 3 (metrics missing). Live bundles lack loss, latency, retry and DHCP pool figures, so expect 3 unless you add them from the UI.

`site_onboarding.py` plans from a snapshot file you provide (`--input`); it does not read the controller.
