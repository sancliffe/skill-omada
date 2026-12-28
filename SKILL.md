---
name: omada-diagnostics
description: >
  Read-only diagnostic evidence collector, site discovery/onboarding planner,
  and decision-support skill for TP-Link Omada SDN controllers (OC200, OC300,
  Software Controller), gateways, switches, EAPs, clients, DHCP, DNS, PoE, and
  WAN links. Optimized for Google Antigravity and Google Gemini skill workflows.
metadata:
  author: steanlabs
  version: 2.2.0-site-onboard
  workflows:
    - workflows/triage-workflow.md
    - workflows/evidence-collection.md
    - workflows/antigravity-gemini-handoff.md
    - workflows/site-onboarding.md
  safety:
    default_mode: read-only
    requires_confirmation_for_mutations: true
---

# Omada Diagnostics & Troubleshooting Skill

## When to Use
- Gathering multi-layer evidence before changing Omada WAN, VLAN, ACL, PoE, or wireless settings.
- Discovering an existing site's inventory, topology, VLANs, PoE headroom, and security baseline.
- Generating a safe, dry-run onboarding plan and preflight checklist for a new Omada site.
- Exporting redacted JSON/Markdown diagnostic bundles for Antigravity or Gemini reviews.

## Workflow Contract
1. **Read-Only First:** Collect telemetry, site inventories, and dry-run onboarding plans before proposing mutations.
2. **Explicit Mutation Gate:** Never create sites, adopt devices, or push VLAN/SSID/firewall changes without explicit confirmation.
3. **Decision-Ready Output:** Always return Symptom Summary (or Site Profile), Verified Evidence, Ranked Hypotheses / Readiness Gaps, Next Diagnostic Commands, and Reversible Remediation Steps.
4. **Secret Hygiene:** Redact tokens, PSKs, cookies, and auth headers prior to sharing.

## Bundled Assets
- `workflows/site-onboarding.md` - Step-by-step site discovery and dry-run onboarding workflow.
- `scripts/site_onboarding.py` - Site inventory/readiness collector and dry-run onboarding plan generator.
- `examples/site_onboarding_report.py` - Markdown report renderer for site discovery and onboarding plans.
- `references/site-onboarding-contract.md` - JSON schema for site profiles and onboarding plans.
- `tests/test_site_onboarding.py` - Unit tests for site profiling, gap detection, and plan generation.
