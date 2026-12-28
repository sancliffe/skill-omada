---
name: omada-diagnostics
description: >
  Read-only diagnostic evidence collector, site discovery/onboarding planner,
  compliance/drift auditor, and decision-support skill for TP-Link Omada SDN
  controllers (OC200, OC300, Software Controller), gateways, switches, EAPs,
  clients, DHCP, DNS, PoE, and WAN links. Optimized for Google Antigravity
  and Google Gemini skill workflows.
metadata:
  author: steanlabs
  version: 2.3.0-guardrails-export
  workflows:
    - workflows/triage-workflow.md
    - workflows/evidence-collection.md
    - workflows/antigravity-gemini-handoff.md
    - workflows/site-onboarding.md
    - workflows/drift-and-export.md
  safety:
    default_mode: read-only
    requires_confirmation_for_mutations: true
---

# Omada Diagnostics & Troubleshooting Skill

## When to Use
- Gathering multi-layer evidence before changing Omada WAN, VLAN, ACL, PoE, or wireless settings.
- Discovering an existing site's inventory, topology, VLANs, PoE headroom, and security baseline.
- Generating a safe, dry-run onboarding plan and preflight checklist for a new Omada site.
- Detecting configuration/metric drift against a baseline and exporting redacted Markdown/JSON handoff packs for Antigravity or Gemini.

## Workflow Contract
1. **Read-Only First:** Collect telemetry, site inventories, drift checks, and dry-run onboarding plans before proposing mutations.
2. **Explicit Mutation Gate:** Never create sites, adopt devices, or push VLAN/SSID/firewall changes without explicit confirmation.
3. **Decision-Ready Output:** Always return Summary, Verified Evidence, Ranked Findings / Drift Alerts, Next Diagnostic Commands, and Reversible Remediation Steps.
4. **Secret Hygiene:** Redact tokens, PSKs, cookies, and auth headers prior to sharing or exporting.

## Bundled Assets
- `workflows/drift-and-export.md` - Drift detection and agent handoff pack workflow.
- `scripts/drift_guard.py` - Baseline drift detector with configurable thresholds and exit codes.
- `scripts/export_handoff_pack.py` - Generates redacted Markdown + JSON executive/engineer handoff bundles.
- `references/drift-policy-contract.md` - JSON schema for drift policies and alert outputs.
- `examples/handoff_pack_demo.py` - End-to-end demo producing a sanitized handoff pack.
- `tests/test_drift_and_export.py` - Unit tests for drift evaluation, threshold gating, and redaction.
