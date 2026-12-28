---
name: omada-diagnostics
description: >
  Diagnose and gather troubleshooting evidence for TP-Link Omada SDN controllers
  (OC200, OC300, Software Controller), gateways, switches, EAPs, clients, DHCP,
  DNS, PoE, and WAN links. Optimized for Google Antigravity and Google Gemini
  skill workflows with read-only evidence collection and decision-ready reports.
metadata:
  author: steanlabs
  version: 2.0.0-diag
  workflows:
    - workflows/triage-workflow.md
    - workflows/evidence-collection.md
  safety:
    default_mode: read-only
    requires_confirmation_for_mutations: true
---

# Omada Diagnostics & Troubleshooting Skill

## When to Use
- Investigating WAN packet loss, failover flaps, VPN tunnels, or DHCP/DNS failures.
- Diagnosing client roaming drops, sticky clients, interference, or AP channel/power issues.
- Auditing PoE budget exhaustion, switch port errors/trunks, or offline/isolated mesh nodes.
- Producing a structured evidence bundle before making controller or firewall changes.

## Execution Contract (Antigravity & Gemini)
1. **Default to Read-Only:** Gather telemetry, snapshots, and logs first. Never mutate controller config, reboot devices, or push firmware without explicit user approval.
2. **Collect Before Concluding:** Run `scripts/collect_diagnostics.py` (or `--fixture` in offline/test environments) to capture normalized evidence before recommending remediation.
3. **Redact Secrets:** Strip tokens, passwords, PSKs, cookies, and private IPs when sharing bundles externally.
4. **Decision Output:** Always return: (a) Symptom Summary, (b) Verified Evidence, (c) Ranked Hypotheses, (d) Next Diagnostic Commands, and (e) Safe Remediation Steps.

## Bundled Assets
- `workflows/triage-workflow.md` - Step-by-step agent workflow for incidents.
- `workflows/evidence-collection.md` - Data-gathering checklist by OSI layer.
- `references/troubleshooting-matrix.md` - Symptom-to-evidence-to-decision lookup table.
- `references/diagnostic-evidence-contract.md` - JSON schema for diagnostic bundles.
- `scripts/collect_diagnostics.py` - Evidence collector, sanitizer, and decision scorer.
- `examples/diagnostic_bundle_triage.py` - End-to-end triage report generator.
- `tests/test_diagnostics.py` - Verification suite.
