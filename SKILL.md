---
name: omada-controller
description: Diagnose and manage TP-Link Omada SDN Controllers (OC200, OC300, Software Controller) using tplink-omada-client and the omada CLI. Trigger on symptoms like Wi-Fi clients dropping while roaming, APs or switches going offline or isolating, intermittent internet loss, packet loss, DHCP/DNS/portal faults, VLAN/PoE/VPN audits, or firmware and certificate checks.
---

# Omada Controller

Read-only-first diagnostics and automation for TP-Link Omada SDN (`tplink-omada-client` 1.5.15, Python 3.13+) in Google Antigravity and Gemini CLI.

## Symptom Routing
1. **Wi-Fi clients dropping while roaming:** `examples/roaming_drop_triage.py --json` -> `examples/ap_radio_audit.py --json` -> manual UI roaming/DFS checks (`references/diagnostics.md`).
2. **AP or switch offline / isolating:** `examples/offline_device_triage.py --json` -> `examples/mesh_isolation_audit.py --json` -> `examples/poe_port_audit.py --json`.
3. **Intermittent internet loss:** `examples/wan_loss_triage.py --json` -> `examples/diagnostic_triage.py --json` -> `examples/network_check_triage.py --json`.

## Guardrails
- Read-only by default. Ask for explicit confirmation before changing settings, rebooting devices, running high-count pings, or starting captures.
- Report unavailable SDK fields as `"not checked"`, never zero or healthy.
- Never output or commit passwords, tokens, PSKs, `.env`, `omada.cfg`, or keystores.
- See `references/diagnostics.md`, `references/cli-commands.md`, `references/python-api.md`, and `references/vlan-and-certs.md` for details.
