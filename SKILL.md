---
name: omada-diagnostics
description: >
  Read-only diagnostic evidence collector, site discovery/onboarding planner,
  drift auditor, correlation engine, and runbook synthesizer for TP-Link Omada
  SDN controllers (OC200, OC300, Software Controller), gateways, switches, EAPs,
  clients, DHCP, DNS, PoE, and WAN links. Optimized for Google Antigravity
  and Google Gemini skill workflows.
metadata:
  author: steanlabs
  version: 2.4.0-correlate-runbooks
  workflows:
    - workflows/triage-workflow.md
    - workflows/evidence-collection.md
    - workflows/antigravity-gemini-handoff.md
    - workflows/site-onboarding.md
    - workflows/drift-and-export.md
    - workflows/correlation-and-runbooks.md
  safety:
    default_mode: read-only
    requires_confirmation_for_mutations: true
---

# Omada Diagnostics & Troubleshooting Skill

## When to Use
- Gathering multi-layer evidence before changing Omada WAN, VLAN, ACL, PoE, or wireless settings.
- Correlating multi-signal anomalies (e.g., PoE drops + AP flaps + DHCP exhaustion) into compound root-cause hypotheses.
- Generating dry-run, reversible runbooks and pre-change checklists for Antigravity or Gemini agents.
- Exporting redacted JSON/Markdown bundles and diffing before/after snapshots.

## Workflow Contract
1. **Read-Only First:** Collect telemetry, site inventories, drift checks, and correlation reports before proposing mutations.
2. **Explicit Mutation Gate:** Never create sites, adopt devices, or push VLAN/SSID/firewall changes without explicit confirmation.
3. **Decision-Ready Output:** Always return Summary, Verified Evidence, Compound Hypotheses, Next Diagnostic Commands, and Reversible Runbook Steps.
4. **Secret Hygiene:** Redact tokens, PSKs, cookies, and auth headers prior to sharing or exporting.

## Bundled Assets
- `workflows/correlation-and-runbooks.md` - Cross-layer correlation and reversible runbook workflow.
- `scripts/correlate_incidents.py` - Multi-signal incident correlator and confidence booster.
- `scripts/runbook_generator.py` - Generates dry-run, rollback-ready Markdown/JSON runbooks from findings.
- `references/correlation-rules.md` - Compound anomaly rules and decision thresholds.
- `examples/correlation_runbook_demo.py` - End-to-end demo producing a correlated runbook.
- `tests/test_correlation_and_runbooks.py` - Unit tests for compound correlation and runbook generation.
