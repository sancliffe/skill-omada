---
name: omada-diagnostics
description: >
  Read-only diagnostic evidence collector and decision-support skill for TP-Link
  Omada SDN controllers (OC200, OC300, Software Controller), gateways, switches,
  EAPs, clients, DHCP, DNS, PoE, and WAN links. Optimized for Google Antigravity
  and Google Gemini skill workflows.
metadata:
  author: steanlabs
  version: 2.1.0-diag
  workflows:
    - workflows/triage-workflow.md
    - workflows/evidence-collection.md
    - workflows/antigravity-gemini-handoff.md
  safety:
    default_mode: read-only
    requires_confirmation_for_mutations: true
---

# Omada Diagnostics & Troubleshooting Skill

## When to Use
- Gathering multi-layer evidence before changing Omada WAN, VLAN, ACL, PoE, or wireless settings.
- Correlating client roaming drops, packet loss, DHCP exhaustion, or switch port errors.
- Exporting redacted JSON/Markdown diagnostic bundles for Antigravity or Gemini reviews.

## Workflow Contract
1. **Read-Only First:** Collect telemetry, snapshots, and logs before proposing mutations.
2. **Decision-Ready Output:** Always return Symptom Summary, Verified Evidence, Ranked Hypotheses, Next Diagnostic Commands, and Reversible Remediation Steps.
3. **Secret Hygiene:** Run `scripts/collect_diagnostics.py` or `scripts/bundle_diff.py` so tokens, PSKs, cookies, and auth headers are redacted prior to sharing.

## Bundled Assets
- `workflows/antigravity-gemini-handoff.md` - Agent handoff and tool-call contract.
- `scripts/collect_diagnostics.py` - Evidence collector, redactor, and symptom scorer.
- `scripts/bundle_diff.py` - Before/after diagnostic bundle comparator for regression checks.
- `examples/diagnostic_bundle_triage.py` - Markdown triage report generator.
- `tests/test_diagnostics.py` - Unit tests for redaction, scoring, and bundle diffs.
