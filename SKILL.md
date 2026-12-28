---
name: omada-controller
description: Manage and automate TP-Link Omada SDN Controllers (OC200, OC300, Software Controller) using tplink-omada-client (async Python API) and the omada CLI. Use when querying Omada devices, clients, topology, switch ports, PoE, DHCP, VPN, WAN, or VLANs, targeting controllers, managing multi-site setups, uploading HTTPS certificates (PEM, PFX, or JKS), checking firmware updates, or writing tplink-omada-client scripts, or troubleshooting outages, AP isolation, packet loss, and packet captures.
---

# Omada Controller

Interact with TP-Link Omada SDN Controllers using `tplink-omada-client` (async Python API and `omada` CLI) in Google Antigravity and Gemini workflows.

## When to Use
- Listing or inspecting Omada devices (APs, gateways, switches), connected clients, known clients, or network topology
- Checking switch port status, PoE, port profiles, AP LAN/radio settings, DHCP reservations, VPN, or WAN controls
- Troubleshooting outages, isolated APs, packet loss, DHCP/DNS faults, or preparing a packet capture (see `references/diagnostics.md`)
- Previewing or applying VLAN changes (`omada vlan create` / `--apply` or typed requests)
- Targeting controllers, managing multi-site setups, or uploading HTTPS certificates (PEM, PFX, or JKS)
- Checking controller/device firmware status or channels (`omada firmware --channel 0 --release-notes`) on supported controllers

## When Not to Use
- Configuring non-Omada platforms (UniFi, MikroTik, Cisco, consumer Deco/Archer)
- OS-level DNS, routing, or host firewall debugging unrelated to the Omada controller

## Steps
1. Verify Python 3.13+ (`tplink-omada-client` v1.5+, verified against `1.5.15` source) and run `scripts/check_env.py`; avoid the unrelated `omada-client` package on PyPI.
2. Prefer the `omada` CLI for read-only checks and controller targeting before writing scripts; see `references/cli-commands.md`.
3. Store controller URLs, credentials, and site names in environment variables or an untracked XDG/local config file (`0600` permissions) outside version control.
4. For VLAN preview/apply gates, PFX certificate prompts, and routed LAN/DHCP validation, see `references/vlan-and-certs.md`.
5. For async automation and typed VLAN/topology/client workflows (`OmadaSiteClient`, `VlanCreate`, `VlanUpdate`, preview helpers), see `references/python-api.md`.
6. Use the read-only examples in `examples/`: `list_devices.py`, `topology_summary.py`, `poe_port_audit.py`, `client_diagnostics.py`, `vlan_audit.py`, `firmware_check.py`, `wan_vpn_audit.py`, `site_health_report.py`, `switch_port_audit.py`, `dhcp_audit.py`, and `ap_radio_audit.py` (all support `--json` and `--site`). Build new scripts on `examples/_common.py`: connect with `OmadaClient`, then `get_site_client(name)`.
7. For active troubleshooting, follow `references/diagnostics.md`: `diagnostic_triage.py` first, then `mesh_isolation_audit.py`, `network_check_triage.py`, `pcap_helper.py`, or `incident_timeline.py`.
8. Confirm destructive or state-changing actions (VLAN application/deletion, certificate upload, firmware updates, client block/reconnect, device reboot) with the user before execution.

## Gotchas
- The library cannot run Network Check or Packet Capture, or read logs, SSIDs, ACL rules, or PoE budgets. Say so; never report a missing feature as zero.
- Do not construct `OmadaSiteClient` directly with a URL or password; it takes a site ID and an existing API connection.
- `tplink-omada-client` 1.5.15 has no rogue AP scan; do not report zero rogue APs as a finding.
- Never commit `omada.cfg`, `.env`, private keys, keystores, or Omada export spreadsheets/support bundles.
- Escape literal `%` characters as `%%` when editing INI config files directly; prompt-entered passwords do not need escaping.
- Firmware update requests on software controllers or restricted devices can be rejected; verify status in the Omada UI.
