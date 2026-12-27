# omada

Workspace and automation notes for managing TP-Link Omada SDN Controllers (`OC200`, `OC300`, and Software Controller) using the `omada` CLI and `tplink-omada-client` async Python API.

## Repository Scope & Hygiene

This repository uses a strict allowlist in `.gitignore` so only approved documentation and skill definitions are tracked:

- `.gitignore`
- `README.md`
- `SKILL.md`

Exported spreadsheets (`AuthorizedClientList_*.xlsx`, `ClientList_*.xlsx`, `DeviceList_*.xlsx`, `RogueApList_*.xlsx`), log/client archives (`*.zip`), support bundles (`omada_support*.cfg`), and local credential files (`omada.cfg`) are ignored by default to avoid committing MAC addresses, hostnames, IP assignments, controller diagnostics, or secrets.

## Prerequisites

- Python 3.13+ (for `tplink-omada-client` v1.5+)
- Network access to the target Omada SDN Controller
- Credentials stored in environment variables or an untracked local config file

```bash
pip install tplink-omada-client
```

## Quick Start (CLI)

Target a controller and run read-only checks before writing automation scripts:

```bash
omada -t NAME target \
  --url https://your.omada.controller.here \
  --user admin \
  --password password \
  --site MySite \
  --set-default

omada devices
```

For HTTPS certificate updates:

```bash
# PEM chain
omada set-certificate fullchain.pem --key-file privkey.pem

# Java keystore
omada set-certificate keystore.jks --format JKS
```

## Programmatic Usage

Use `OmadaSiteClient` and typed helpers from `tplink_omada_client` (such as `vlans`, `VlanCreate`, `VlanUpdate`, and preview helpers) inside async Python scripts for VLAN changes, port inspection, and inventory automation.

## Operational Notes

- Keep `tplink-omada-client` separate from the unrelated `omada-client` package on PyPI.
- In INI-style config files, escape literal `%` characters in passwords as `%%`.
- Firmware update requests on software controllers or restricted devices may be rejected by the controller; confirm rollout status in the Omada UI.
- Never stage or commit `omada.cfg` or raw controller exports.
