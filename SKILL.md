---
name: omada-diagnostics-antigravity
version: 2.5.0
author: steanlabs
target_runtimes:
  - google-antigravity
  - google-gemini-skills
default_mode: read-only
requires_confirmation_for_mutations: true
---

# SKILLS.md — TP-Link Omada SDN Diagnostics, Onboarding & Remediation

## 1. Purpose & Scope
This skill package (`skill-omada-main`, 94 entries in the current archive) provides deterministic, read-only evidence collection, site discovery and dry-run onboarding, baseline drift guarding, cross-layer incident correlation, SHA-256 bundle verification, and rollback-ready runbook generation for TP-Link Omada SDN environments (OC200, OC300, Software Controller, gateways, switches, EAPs, clients, DHCP, DNS, PoE, and WAN links)[cite: 75, 84, 95, 107, 119, 126].

In **Google Antigravity** and **Google Gemini** agent workflows, this specification defines:
- How agents route prompts to bundled workflows, scripts, examples, references, and tests.
- Strict read-only and mutation-approval guardrails.
- Secret redaction, schema validation, and SHA-256 handoff contracts across multi-step runs.
- Verification gates before and after any controller change.

---

## 2. Repository Inventory & Capability Map

### 2.1 Core Entrypoints & Contracts
| Path | Role in Agent Workflow |
| :--- | :--- |
| `SKILL.md` | Primary skill metadata, routing rules, and safety contract[cite: 119, 126]. |
| `README.md` / `CHANGELOG.md` | Quick-start commands and version history (`2.1.0-diag` through `2.5.0-preflight-pack`)[cite: 72, 73, 116, 117, 126]. |
| `MANIFEST_DIFF.json` | Tracks added/updated files relative to the baseline archive[cite: 118, 126]. |
| `scripts/install.py` / `scripts/validate_skill.py` | Environment installation and skill structure validation[cite: 126]. |
| `scripts/check_env.py` | Runtime/dependency checks prior to collection[cite: 126]. |

### 2.2 Workflows (`workflows/`)
- `workflows/triage-workflow.md`: Symptom-driven root-cause triage loop[cite: 126].
- `workflows/evidence-collection.md`: Read-only capture rules and artifact naming[cite: 126].
- `workflows/antigravity-gemini-handoff.md`: Agent-to-agent handoff, baseline/delta capture, and verification contract[cite: 78, 126].
- `workflows/site-onboarding.md`: Existing-site discovery (`discover`) and dry-run new-site onboarding (`onboard`)[cite: 89, 126].
- `workflows/drift-and-export.md`: Policy-based drift evaluation and sanitized handoff export[cite: 101, 126].
- `workflows/correlation-and-runbooks.md`: Multi-signal correlation and rollback-ready runbook synthesis[cite: 113, 126].
- `workflows/preflight-and-bundle-check.md`: Endpoint/TLS preflight gating and SHA-256 manifest verification[cite: 125, 126].

### 2.3 Scripts (`scripts/`)
- `_redact.py`: Shared secret-stripping utilities for tokens, cookies, PSKs, and auth headers[cite: 126].
- `collect_diagnostics.py`: Multi-layer telemetry collector, redactor, and symptom scorer[cite: 75, 126].
- `bundle_diff.py`: Compares `before` and `after` JSON bundles to compute metric deltas and resolved/new/persistent findings[cite: 77, 126].
- `site_onboarding.py`: Profiles site readiness, PoE headroom, DHCP pressure, and dry-run adoption plans[cite: 87, 126].
- `drift_guard.py`: Evaluates telemetry against configurable WAN, PoE, DHCP, and Wi-Fi thresholds with `--strict` exit codes[cite: 99, 126].
- `export_handoff_pack.py`: Generates redacted `handoff.json` and `handoff.md` bundles[cite: 98, 126].
- `correlate_incidents.py`: Synthesizes compound hypotheses (`CORR-PWR-01`, `CORR-WAN-01`, `CORR-IP-01`) with verification commands[cite: 111, 126].
- `runbook_generator.py`: Builds approval-gated, dry-run `runbook.json` and `runbook.md` artifacts with rollback steps[cite: 110, 126].
- `preflight_check.py`: Validates `OMADA_CONTROLLER_URL` (`https://`), TLS verification posture, and target site[cite: 123, 126].
- `bundle_manifest.py`: Computes SHA-256 checksums and validates JSON `schema_version` integrity[cite: 122, 126].

### 2.4 Reference Contracts (`references/`)
- `agent-workflow.md`, `python-api.md`, `cli-commands.md`: Controller API/CLI conventions and agent usage[cite: 126].
- `diagnostics.md`, `diagnostic-evidence-contract.md`, `troubleshooting-matrix.md`: Evidence requirements and symptom mappings[cite: 126].
- `vlan-and-certs.md`: VLAN trunking and certificate guardrails[cite: 126].
- `site-onboarding-contract.md`: Site profile, gap, and plan schema[cite: 88, 126].
- `drift-policy-contract.md`: Threshold and alert schema[cite: 100, 126].
- `correlation-rules.md`: Compound anomaly matrix[cite: 112, 126].
- `preflight-contract.md`: Preflight status and bundle manifest schema[cite: 124, 126].

### 2.5 Domain Audits & Demos (`examples/`)
Organized around `_common.py` and `pcap_helper.py`[cite: 126]:
- **Controller & Config:** `controller_info_audit.py`, `backup_readiness_audit.py`, `cli_profile_audit.py`, `list_devices.py`, `topology_summary.py`, `omada_config_diff.py`, `telemetry_audit.py`, `incident_timeline.py`.
- **WAN & Routing:** `wan_loss_triage.py`, `wan_failover_audit.py`, `wan_vpn_audit.py`, `acl_vpn_readiness_audit.py`, `network_check_triage.py`, `dhcp_audit.py`, `dhcp_pool_audit.py`.
- **Switching & PoE:** `switch_port_audit.py`, `switch_trunk_audit.py`, `poe_budget_audit.py`, `poe_port_audit.py`, `offline_device_triage.py`.
- **Wireless & Clients:** `ap_radio_audit.py`, `client_diagnostics.py`, `client_roaming_audit.py`, `client_traffic_audit.py`, `roaming_drop_triage.py`, `mesh_isolation_audit.py`, `rogue_ap_audit.py`, `ssid_band_audit.py`, `ssid_security_audit.py`.
- **Security & Firmware:** `security_state_audit.py`, `vlan_audit.py`, `vlan_cert_guardrails.py`, `firmware_check.py`, `firmware_audit_summary.py`.
- **Triage, Handoff & Demos:** `site_health_report.py`, `diagnostic_triage.py`, `diagnostic_bundle_triage.py`, `triage_decision_tree.py`, `site_onboarding_report.py`, `handoff_pack_demo.py`, `correlation_runbook_demo.py`, `preflight_bundle_demo.py`.

### 2.6 Test Suite (`tests/`)
`test_collector.py`, `test_diagnostics.py`, `test_site_onboarding.py`, `test_drift_and_export.py`, `test_correlation_and_runbooks.py`, `test_preflight_and_manifest.py`, and `test_examples.py`[cite: 126].

---

## 3. Non-Negotiable Safety & Governance Rules
1. **Default Read-Only:** Never perform controller mutations (site creation, device adoption, VLAN/SSID/ACL edits, reboots, firmware pushes) during discovery, triage, correlation, or drift checks[cite: 75, 84, 95, 107, 119].
2. **Explicit Approval Gate:** Every proposed change must include a dry-run plan, prechecks, expected impact, and a reversible rollback path before execution[cite: 89, 101, 110, 113, 119].
3. **TLS & Endpoint Hygiene:** Reject non-HTTPS controller URLs in preflight and warn when certificate verification is bypassed[cite: 123].
4. **Secret Redaction:** Scrub tokens, cookies, PSKs, passwords, API keys, and authorization headers before writing handoff packs or sharing logs[cite: 75, 87, 98, 119].

---

## 4. Google Antigravity & Gemini Workflow Playbooks

### Playbook A: Live or Offline Incident Triage
1. Run `python3 scripts/preflight_check.py --out /tmp/preflight.json` (or `--fixture` for offline runs)[cite: 123, 125].
2. Capture baseline evidence via `python3 scripts/collect_diagnostics.py --site <site> --symptom <symptom> --out /tmp/diag_before.json`[cite: 75, 78].
3. Run targeted audit scripts from `examples/` (e.g., `wan_loss_triage.py`, `poe_budget_audit.py`, `roaming_drop_triage.py`) as needed[cite: 111, 126].
4. Evaluate drift (`scripts/drift_guard.py`) and correlate signals (`scripts/correlate_incidents.py`)[cite: 99, 101, 111, 113].
5. Synthesize a dry-run runbook (`scripts/runbook_generator.py`) and export a redacted handoff pack (`scripts/export_handoff_pack.py`)[cite: 98, 110, 113].
6. Generate a checksum manifest (`scripts/bundle_manifest.py`) before attaching artifacts to an Antigravity task or Gemini turn[cite: 122, 125].

### Playbook B: Site Discovery & New-Site Onboarding
1. Profile the site in read-only mode using `scripts/site_onboarding.py --site <site> --mode discover` (or `--mode onboard` for a dry-run plan)[cite: 87, 89].
2. Render a human-readable summary with `examples/site_onboarding_report.py` and verify readiness gaps (`ONB-CTRL-01`, `ONB-NTP-01`, `ONB-VLAN-01`, `ONB-POE-01`, `ONB-DHCP-01`, `ONB-BACKUP-01`)[cite: 86, 87, 126].
3. Obtain explicit operator sign-off on VLAN trunk allowlists, PoE headroom, and backup schedules before any controller adoption[cite: 87, 89, 119].

### Playbook C: Post-Change Regression Verification
1. Capture `/tmp/diag_after.json` after an approved change window[cite: 78].
2. Run `python3 scripts/bundle_diff.py /tmp/diag_before.json /tmp/diag_after.json` to confirm resolved findings and metric deltas[cite: 77, 78].
3. Re-run `drift_guard.py --strict` to verify no warning or critical regressions remain[cite: 99].

---

## 5. Standard Agent Response Contract
Every Antigravity or Gemini final response using this skill should structure findings as:
1. **Summary & Mode:** Site, mode (`read-only` / `dry-run`), preflight status, and redaction confirmation[cite: 75, 87, 98, 119, 123].
2. **Verified Evidence:** Exact counters, audit outputs, and bundle references/checksums[cite: 78, 119, 122].
3. **Ranked Hypotheses & Drift/Readiness Gaps:** Prioritized findings and compound correlations[cite: 75, 87, 99, 111, 119].
4. **Next Diagnostic Commands:** Minimal read-only commands to narrow ambiguity[cite: 75, 98, 119].
5. **Reversible Remediation & Rollback:** Approval-gated steps and backup restore criteria[cite: 89, 110, 113, 119].

---

## 6. Local Validation Commands
```bash
python3 skill-omada-main/scripts/validate_skill.py
python3 skill-omada-main/examples/preflight_bundle_demo.py
python3 skill-omada-main/examples/correlation_runbook_demo.py
python3 -m unittest discover -s skill-omada-main/tests -v