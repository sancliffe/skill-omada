# skill-omada-main

Read-only diagnostic evidence collector, site discovery and dry-run onboarding planner, baseline drift auditor, cross-layer correlation engine, rollback-ready runbook synthesizer, and SHA-256 bundle verifier for **TP-Link Omada SDN** controllers (`OC200`, `OC300`, Software Controller), gateways, switches, EAPs, clients, DHCP, DNS, PoE, and WAN links.

Optimized for **Google Antigravity** and **Google Gemini** skill workflows with strict read-only defaults, explicit mutation approval gates, and secret redaction.

## Compatibility & Safety
- **Python:** `>=3.13`
- **Omada Controller:** `v5.9.9` through `v6.3` / `v5.14`
- **API Client:** `tplink-omada-client>=1.5.15`
- **Default Mode:** Read-only (`requires_confirmation_for_mutations: true`)
- **Secret Hygiene:** Redacts tokens, cookies, PSKs, passwords, API keys, and authorization headers prior to export.

## Repository Layout
- `SKILL.md` — Primary agent routing, trigger terms, safety guardrails, and output contract (`2.6.0-antigravity-gemini`).
- `CHANGELOG.md` & `MANIFEST_DIFF.json` — Release notes and 94-entry baseline delta tracking.
- `workflows/` — End-to-end playbooks for triage, evidence capture, Antigravity/Gemini handoffs, site onboarding, drift/export, correlation/runbooks, and preflight/bundle checks.
- `references/` — JSON contracts, API/CLI guides, correlation rules, VLAN/cert guardrails, and troubleshooting matrices.
- `scripts/` — Preflight checks, diagnostic collection, bundle diffing, SHA-256 manifests, site onboarding, drift guarding, incident correlation, runbook generation, handoff packing, redaction, environment checks, and validation.
- `examples/` — Shared `_common.py` helpers, `pcap_helper.py`, domain audits (`wan_*`, `poe_*`, `switch_*`, `ap_radio_audit.py`, `client_*`, `dhcp_*`, `vlan_*`, `ssid_*`, `security_state_audit.py`, `firmware_*`), triage scripts, and demos.
- `tests/` — Unit and integration coverage across collector, diagnostics, onboarding, drift/export, correlation/runbooks, preflight/manifest, and examples.

## Quick Start

### 1. Validate Skill & Run Unit Tests
```bash
python3 scripts/validate_skill.py
python3 scripts/check_env.py
python3 -m unittest discover -s tests -v
```

### 2. Preflight & Offline Fixture Triage
```bash
python3 scripts/preflight_check.py --fixture --out /tmp/preflight.json
python3 scripts/collect_diagnostics.py --site Default --symptom wan_loss --fixture --out /tmp/diag_before.json
```

### 3. Site Discovery & Dry-Run Onboarding
```bash
python3 scripts/site_onboarding.py --site Branch-01 --mode discover --fixture --out /tmp/site_discover.json
python3 scripts/site_onboarding.py --site Branch-01 --mode onboard --fixture --out /tmp/site_onboard.json
python3 examples/site_onboarding_report.py
```

### 4. Drift Guard, Correlation & Runbooks
```bash
python3 scripts/drift_guard.py --baseline /tmp/diag_before.json --current /tmp/diag_before.json --out /tmp/drift.json
python3 scripts/correlate_incidents.py --fixture --out /tmp/correlated.json
python3 scripts/runbook_generator.py --input /tmp/correlated.json --out-dir /tmp/runbook
```

### 5. Handoff Pack, Manifest & Regression Diff
```bash
python3 scripts/export_handoff_pack.py --site Branch-01 --input /tmp/correlated.json --out-dir /tmp/handoff
python3 scripts/bundle_manifest.py --dir /tmp/handoff --out /tmp/manifest.json
python3 scripts/bundle_diff.py /tmp/diag_before.json /tmp/diag_before.json
```

## Agent Handoff Contract
Every Antigravity or Gemini final response using this skill should report:
1. **Summary & Mode** (site, read-only/dry-run posture, preflight result, redaction status)
2. **Verified Evidence** (counters, audit outputs, bundle paths, SHA-256 digests)
3. **Ranked Hypotheses & Gaps** (findings, drift alerts, compound correlations, onboarding gaps)
4. **Next Diagnostic Commands** (minimal read-only checks)
5. **Reversible Remediation & Rollback** (approval-gated steps and restore criteria)
