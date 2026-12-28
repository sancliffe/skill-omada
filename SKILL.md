---
name: omada-controller
description: Diagnose and inspect TP-Link Omada networks (OC200, OC300, Software Controller) with tplink-omada-client. Use when Wi-Fi clients drop or roam badly, an AP or switch is offline or isolated, internet or WAN is intermittent, DHCP or DNS fails, PoE is near capacity, packets need capturing, or when listing Omada devices, clients, ports, VLANs, VPN or firmware, planning a new site, or writing Omada scripts.
metadata:
  version: "2.4.0"
---

# Omada Controller

## Rules
- Read-only by default. Confirm with the user before any change, active test, capture or Terminal session.
- Report anything not measured as "not checked", never as zero or healthy.
- `--fixture` output is sample data. Never present it as the user's network.
- Keep credentials in environment variables (`OMADA_URL`, `OMADA_USERNAME`, `OMADA_PASSWORD`, `OMADA_SITE`). Never print or commit them.

## Start here
1. Check the environment: `python3 scripts/check_env.py` (Python 3.13+, `tplink-omada-client` 1.5.15; not `omada-client`).
2. Collect evidence: `python3 scripts/collect_diagnostics.py --symptom <symptom> --out before.json`
3. Follow `references/agent-workflow.md`.

## Scripts by symptom
| Symptom | Script |
| --- | --- |
| Clients drop while roaming | `examples/roaming_drop_triage.py` |
| AP or switch offline | `examples/offline_device_triage.py`, `examples/mesh_isolation_audit.py` |
| Intermittent internet | `examples/wan_loss_triage.py`, then `examples/network_check_triage.py` |
| DHCP, DNS, portal, VoIP | `examples/dhcp_pool_audit.py`, `examples/pcap_helper.py` |
| Event correlation | `examples/incident_timeline.py` |
| Blocked traffic | `examples/security_state_audit.py` (from a file you fill in) |

Other read-only audits are in `examples/`; run any with `--help`.

## References
- `references/agent-workflow.md`: collect, decide, verify, hand off
- `references/diagnostics.md`, `references/troubleshooting-matrix.md`: decision trees and tool limits
- `references/cli-commands.md`, `references/python-api.md`, `references/vlan-and-certs.md`: CLI, API, VLAN and certificates
- `references/*-contract.md`: JSON shapes

## Gotchas
- The library cannot run Network Check or Packet Capture, or read events, SSIDs, ACL rules, rogue APs or PoE budgets.
- Do not construct `OmadaSiteClient` with a URL; use `OmadaClient.get_site_client()`.
