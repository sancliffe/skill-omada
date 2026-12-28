---
name: omada-diagnostics
description: >
  Read-only diagnostic evidence collector, site discovery/onboarding planner,
  drift auditor, correlation engine, runbook synthesizer, and live-readiness
  verifier for TP-Link Omada SDN controllers (OC200, OC300, Software
  Controller), gateways, switches, EAPs, clients, DHCP, DNS, PoE, and WAN
  links. Optimized for Google Antigravity and Google Gemini skill workflows.
metadata:
  author: steanlabs
  version: 2.5.0-preflight-pack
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
---

# Omada Diagnostics & Troubleshooting Skill

## When to Use
- Gathering multi-layer evidence before changing Omada WAN, VLAN, ACL, PoE, or wireless settings.
- Validating controller API/CLI preflight readiness, TLS/DNS sanity, and bundle schema integrity before invoking agents.
- Correlating multi-signal anomalies into compound root-cause hypotheses and rollback-ready runbooks.
- Exporting redacted JSON/Markdown bundles and diffing before/after snapshots.

## Workflow Contract
1. **Read-Only First:** Collect telemetry, preflight checks, site inventories, drift checks, and correlation reports before proposing mutations.
2. **Explicit Mutation Gate:** Never create sites, adopt devices, or push VLAN/SSID/firewall changes without explicit confirmation.
3. **Decision-Ready Output:** Always return Summary, Verified Evidence, Compound Hypotheses / Preflight Gates, Next Diagnostic Commands, and Reversible Runbook Steps.
4. **Secret Hygiene:** Redact tokens, PSKs, cookies, and auth headers prior to sharing or exporting.

## Bundled Assets
- `workflows/preflight-and-bundle-check.md` - Preflight readiness and bundle integrity workflow.
- `scripts/preflight_check.py` - Checks controller reachability inputs, env vars, clock/NTP hints, and bundle contracts.
- `scripts/bundle_manifest.py` - Computes SHA-256 checksums and validates JSON bundle schemas for Antigravity/Gemini handoffs.
- `references/preflight-contract.md` - Schema for preflight check results and bundle manifests.
- `examples/preflight_bundle_demo.py` - End-to-end demo producing a verified bundle manifest.
- `tests/test_preflight_and_manifest.py` - Unit tests for preflight checks, redaction, and checksum manifests.
