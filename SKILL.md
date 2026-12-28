---
name: omada-controller
description: Manage and automate TP-Link Omada SDN Controllers (OC200, OC300, Software Controller) using tplink-omada-client (async Python API) and the omada CLI. Use when querying Omada devices, clients, switch ports, or VLANs, targeting controllers, managing multi-site setups, uploading HTTPS certificates (PEM or JKS), checking firmware updates, or writing tplink-omada-client scripts.
---

# Omada Controller

Interact with TP-Link Omada SDN Controllers using `tplink-omada-client` (async Python API and `omada` CLI) in Google Antigravity and Gemini workflows.

## When to Use
- Listing or inspecting Omada devices (APs, gateways, switches) and connected clients
- Checking switch port status, AP LAN ports, or gateway WAN port controls
- Creating, updating, previewing, or deleting VLANs with typed requests
- Targeting controllers, managing multi-site setups, or uploading HTTPS certificates (PEM or JKS)
- Checking firmware status or initiating controller-supported updates

## When Not to Use
- Configuring non-Omada platforms (UniFi, MikroTik, Cisco, consumer Deco/Archer)
- OS-level DNS, routing, or host firewall debugging unrelated to the Omada controller

## Steps
1. Verify Python 3.13+ (`tplink-omada-client` v1.5+, latest checked `1.5.15`) and run `scripts/check_env.py`; avoid the unrelated `omada-client` package on PyPI.
2. Prefer the `omada` CLI for read-only checks and controller targeting before writing scripts; see `references/cli-commands.md`.
3. Store controller URLs, credentials, and site names in environment variables or an untracked XDG/local config file outside version control.
4. For async automation and typed VLAN workflows (`OmadaSiteClient`, `VlanCreate`, `VlanUpdate`, preview helpers), see `references/python-api.md`.
5. For a quick read-only device inventory script, see `examples/list_devices.py` (supports `--json` and `--site`).
6. Confirm destructive or state-changing actions (VLAN deletion, certificate upload, firmware updates) with the user before execution.

## Gotchas
- Never commit `omada.cfg`, `.env`, private keys, keystores, or Omada export spreadsheets/support bundles.
- Escape literal `%` characters in INI config passwords as `%%`.
- Firmware update requests on software controllers or restricted devices can be rejected; verify status in the Omada UI.
