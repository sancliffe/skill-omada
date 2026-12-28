---
name: omada-diagnostics
description: >
  Read-only diagnostic evidence collector, site discovery and dry-run onboarding
  planner, baseline drift auditor, cross-layer correlation engine, runbook
  synthesizer, and SHA-256 bundle verifier for TP-Link Omada SDN controllers
  (OC200, OC300, Software Controller), gateways, switches, EAPs, clients, DHCP,
  DNS, PoE, and WAN links. Optimized for Google Antigravity and Google Gemini
  skill workflows.
metadata:
  author: steanlabs
  version: 2.6.0-antigravity-gemini
  compatible_python: ">=3.13"
  compatible_omada: "v5.9.9 - v6.3 / v5.14"
  compatible_client: "tplink-omada-client>=1.5.15"
  workflows:
    - workflows/triage-workflow.md
    - workflows/evidence-collection.md
    - workflows/antigravity-gemini-handoff.md
    - workflows/site-onboarding.md
    - workflows/drift-and-export.md
    - workflows/correlation-and-runbooks.md
    - workflows/preflight-and-bundle-check.md
  safety:
    default_mode: read-only
    requires_confirmation_for_mutations: true
    secret_redaction: required
---

# Omada Diagnostics & Troubleshooting Skill

## Purpose & Agent Routing
Use this skill to investigate, audit, onboard, correlate, and document TP-Link Omada SDN deployments without risking unplanned controller mutations. It is structured for progressive disclosure in **Google Antigravity** (task execution, CLI/file verification, diffing, and CI gates) and **Google Gemini** (symptom routing, multi-layer reasoning, executive/engineer handoffs, and approval-gated remediation plans).

### Trigger Terms & Intents
- **Symptoms:** roaming drops, sticky clients, Wi-Fi retries, packet loss, WAN failover, DHCP exhaustion, PoE budget drops, switch port errors, offline APs/switches, firmware drift, TLS/cert guardrails.
- **Lifecycle tasks:** site discovery, new-site onboarding plans, baseline drift checks, before/after bundle diffs, incident correlation, dry-run runbooks, SHA-256 handoff manifests.

## Non-Negotiable Safety & Governance Guardrails
1. **Read-Only by Default:** Never create sites, adopt devices, modify VLANs/SSIDs/ACLs, reboot hardware, or push firmware during discovery, triage, correlation, or drift checks.
2. **Explicit Mutation Gate:** Propose changes only as dry-run steps with prechecks, blast-radius notes, and reversible rollback commands; wait for explicit operator confirmation before mutating state.
3. **Preflight & TLS Hygiene:** Validate HTTPS controller endpoints, TLS verification posture, and target site context before live collection (`scripts/preflight_check.py`).
4. **Secret Hygiene:** Redact tokens, cookies, PSKs, passwords, API keys, and authorization headers prior to exporting or sharing bundles (`scripts/_redact.py` and shared helpers).

## Execution Modes & Tooling Contract
- **Live Controller Mode:** Uses `tplink-omada-client` (`>=1.5.15`) and shared helpers in `examples/_common.py` (`build_arg_parser`, `create_site_client`, `safe_attr`, `status_name`, `safe_int`, `safe_float`, `safe_str`, `clamp_pct`, `safe_bool`, `safe_list`, `safe_dict`, `redact_text`) with `--help` and `--json` support.
- **Offline / Fixture Mode:** Accepts pre-captured JSON snapshots (`--input`) or deterministic fixtures (`--fixture`) for CI, sandboxed reviews, and regression tests.
- **Artifact Verification:** Pair exported JSON/Markdown bundles with `scripts/bundle_manifest.py` (SHA-256 + `schema_version` checks) and `scripts/bundle_diff.py` (before/after deltas).

## End-to-End Workflows
1. **Preflight (`workflows/preflight-and-bundle-check.md`):** Verify HTTPS URL, TLS posture, and site name via `scripts/preflight_check.py`.
2. **Evidence Collection (`workflows/evidence-collection.md` & `workflows/triage-workflow.md`):** Capture redacted diagnostics via `scripts/collect_diagnostics.py` and targeted `examples/*_audit.py` / `examples/*_triage.py` scripts.
3. **Site Discovery & Onboarding (`workflows/site-onboarding.md`):** Profile existing sites (`--mode discover`) or stage reversible onboarding plans (`--mode onboard`) via `scripts/site_onboarding.py`.
4. **Drift & Regression (`workflows/drift-and-export.md`):** Detect threshold breaches via `scripts/drift_guard.py --strict` and compare snapshots via `scripts/bundle_diff.py`.
5. **Correlation & Runbooks (`workflows/correlation-and-runbooks.md`):** Combine findings and drift alerts via `scripts/correlate_incidents.py`, then synthesize rollback-ready runbooks via `scripts/runbook_generator.py`.
6. **Agent Handoff (`workflows/antigravity-gemini-handoff.md`):** Export sanitized `handoff.json` / `handoff.md` via `scripts/export_handoff_pack.py` and seal with `scripts/bundle_manifest.py`.

## Bundled Assets Index
- **Scripts (`scripts/`):** `_redact.py`, `bundle_diff.py`, `bundle_manifest.py`, `check_env.py`, `collect_diagnostics.py`, `correlate_incidents.py`, `drift_guard.py`, `export_handoff_pack.py`, `install.py`, `preflight_check.py`, `runbook_generator.py`, `site_onboarding.py`, `validate_skill.py`.
- **References (`references/`):** `agent-workflow.md`, `cli-commands.md`, `correlation-rules.md`, `diagnostic-evidence-contract.md`, `diagnostics.md`, `drift-policy-contract.md`, `preflight-contract.md`, `python-api.md`, `site-onboarding-contract.md`, `troubleshooting-matrix.md`, `vlan-and-certs.md`.
- **Examples (`examples/`):** `_common.py`, `pcap_helper.py`, domain audits (`wan_*`, `poe_*`, `switch_*`, `ap_radio_audit.py`, `client_*`, `dhcp_*`, `vlan_*`, `ssid_*`, `security_state_audit.py`, `firmware_*`), triage scripts, and demos (`site_onboarding_report.py`, `handoff_pack_demo.py`, `correlation_runbook_demo.py`, `preflight_bundle_demo.py`).
- **Tests (`tests/`):** `test_collector.py`, `test_correlation_and_runbooks.py`, `test_diagnostics.py`, `test_drift_and_export.py`, `test_examples.py`, `test_preflight_and_manifest.py`, `test_site_onboarding.py`.

## Required Output Structure
Every final response should include:
- **Summary & Mode:** Target site, `read-only`/`dry-run` status, preflight outcome, and redaction check.
- **Verified Evidence:** Exact counters, audit outputs, and bundle paths/SHA-256 digests.
- **Ranked Hypotheses & Gaps:** Prioritized findings, drift alerts, compound correlations, or onboarding gaps.
- **Next Diagnostic Commands:** Minimal read-only commands to narrow root cause.
- **Reversible Remediation & Rollback:** Approval-gated steps and backup restore criteria.
