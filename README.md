# omada-controller

Skill bundle, CLI notes, and async Python examples for managing TP-Link Omada SDN Controllers (`OC200`, `OC300`, and Software Controller) using the `omada` CLI and `tplink-omada-client`. Designed for **Google Antigravity** and **Google Gemini** skill workflows.

## Installation & Placement

- **Google Antigravity (workspace):** `.agents/skills/omada-controller/`
- **Google Antigravity / Gemini CLI (global):** `~/.gemini/config/skills/omada-controller/`

## Repository Structure

- `SKILL.md` — Skill entrypoint, YAML frontmatter, triggers, workflow, and safety guardrails
- `references/cli-commands.md` — `omada` CLI targeting, firmware channels, VLAN preview/apply, and certificate notes
- `references/vlan-and-certs.md` — VLAN preview scope gates, PFX password prompts, and routed LAN/DHCP warnings
- `references/python-api.md` — Async `OmadaSiteClient` patterns, submodules, and typed VLAN notes
- `scripts/check_env.py` — Environment, package hygiene, and XDG/env check
- `examples/list_devices.py` — Read-only async device inventory script (`--json` and `--site` supported)
- `examples/topology_summary.py` — Read-only site topology, device, and client count script (`--json` and `--site` supported)
- `examples/poe_port_audit.py` — Read-only switch and PoE audit script (`--json` and `--site` supported)
- `examples/client_diagnostics.py` — Read-only active and known client diagnostics (`--json`, `--site`, `--wireless-only`)
- `examples/vlan_audit.py` — Read-only VLAN and LAN network audit (`--json`, `--site`)
- `examples/firmware_check.py` — Read-only firmware and release-channel check (`--json`, `--site`, `--channel`)
- `examples/wan_vpn_audit.py` — Read-only WAN, VPN, and DHCP reservation posture audit (`--json`, `--site`)
- `examples/site_health_report.py` — Aggregate read-only site health report (`--json`, `--site`)
- `examples/switch_port_audit.py` — Read-only switch port link-state, PoE, and profile audit (`--json`, `--site`, `--down-only`)
- `examples/rogue_ap_audit.py` — Read-only rogue AP and managed EAP inventory check (`--json`, `--site`)
- `CHANGELOG.md` — Summary of skill and repository updates
- `.gitignore` — Ignores credentials, keystores, Python caches, and Omada export files

## Prerequisites

- Python 3.13+ (for `tplink-omada-client` v1.5+; verified against upstream `1.5.15`)
- Network access to the target Omada SDN Controller
- Credentials stored in environment variables or an untracked local/XDG config file (`0600` permissions)

```bash
pip install tplink-omada-client
python3 scripts/check_env.py
python3 examples/switch_port_audit.py --site Default --down-only --json
python3 examples/rogue_ap_audit.py --site Default --json
```
