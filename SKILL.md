---
name: omada-controller
description: Manage and automate TP-Link Omada SDN Controllers (OC200, OC300, Software Controller) using the tplink-omada-client Python library and omada CLI. Use when querying devices, clients, ports, or VLANs, targeting controllers, rotating HTTPS certificates, triggering firmware updates, or writing async Python automation.
---

# omada-controller

Interact with TP-Link Omada SDN Controllers using `tplink-omada-client` (async Python API and `omada` CLI).

## When to Use

- Listing or inspecting Omada devices (APs, gateways, switches) and connected clients
- Checking switch port status, AP LAN ports, or gateway WAN port controls
- Creating, updating, previewing, or deleting VLANs with typed requests
- Targeting controllers, managing multi-site setups, or uploading HTTPS certificates (PEM or JKS)
- Checking firmware status or initiating controller-supported updates

## Workflow

1. Verify Python 3.13+ for `tplink-omada-client` v1.5+ (`pip install tplink-omada-client`).
2. Start with read-only CLI checks and controller targeting:
   - `omada -t NAME target --url https://your.omada.controller.here --user admin --password password --site MySite --set-default`
   - `omada devices`
3. Keep controller URLs, usernames, and passwords in environment variables or an untracked local config file outside version control.
4. Use `OmadaSiteClient` and typed helpers from `tplink_omada_client` (such as `vlans`, `VlanCreate`, `VlanUpdate`, and preview helpers) in async Python scripts, and preview mutations before applying.
5. Rotate TLS certificates via CLI:
   - PEM chain: `omada set-certificate fullchain.pem --key-file privkey.pem`
   - Java keystore: `omada set-certificate keystore.jks --format JKS`

## Gotchas & Guardrails

- Never commit `omada.cfg`, credential files, or exported controller spreadsheets/support bundles to Git.
- Escape literal `%` characters in INI config passwords as `%%`.
- Firmware update requests on software controllers or restricted devices may be rejected by the controller; verify progress in the Omada UI.
- Keep `tplink-omada-client` separate from the unrelated `omada-client` package on PyPI.

## Safety
- **Always confirm before mutating live infrastructure**: Require explicit user approval before running VLAN deletions, port state changes, certificate replacements, or firmware updates.
- **Escape INI secrets**: In INI config files, escape literal `%` in passwords as `%%`.
- **Firmware caveats**: Software controllers or restricted devices may reject automated firmware update requests; direct the user to verify progress in the Omada UI.