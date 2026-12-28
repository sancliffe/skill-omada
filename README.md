# omada-controller

Skill bundle, CLI notes, and async Python examples for managing TP-Link Omada SDN Controllers (`OC200`, `OC300`, and Software Controller) using the `omada` CLI and `tplink-omada-client`. Designed for **Google Antigravity** and **Google Gemini** skill workflows.

## Installation & Placement

- **Google Antigravity (workspace):** `.agents/skills/omada-controller/`
- **Google Antigravity / Gemini CLI (global):** `~/.gemini/config/skills/omada-controller/`

## Repository Structure

- `SKILL.md` — Skill entrypoint, YAML frontmatter, triggers, workflow, and safety guardrails
- `references/cli-commands.md` — `omada` CLI targeting, firmware channels, VLAN preview/apply, and certificate notes
- `references/vlan-and-certs.md` — VLAN preview scope gates, PFX password prompts, and routed LAN/DHCP warnings
- `references/diagnostics.md` — Troubleshooting decision table, tool limits, and guardrails
- `references/python-api.md` — Async `OmadaSiteClient` patterns, submodules, and typed VLAN notes
- `scripts/check_env.py` — Environment, package hygiene, and XDG/env check
- `examples/_common.py` — Shared env/client/argparse helpers for read-only example scripts
- `examples/list_devices.py` — Read-only async device inventory script (`--json`, `--site`)
- `examples/topology_summary.py` — Read-only site topology, device, and client count script (`--json`, `--site`)
- `examples/poe_port_audit.py` — Read-only switch and PoE audit script (`--json`, `--site`)
- `examples/client_diagnostics.py` — Read-only active and known client diagnostics (`--json`, `--site`, `--wireless-only`)
- `examples/vlan_audit.py` — Read-only VLAN and LAN network audit (`--json`, `--site`)
- `examples/firmware_check.py` — Read-only firmware and release-channel check (`--json`, `--site`, `--channel`)
- `examples/wan_vpn_audit.py` — Read-only WAN, VPN, and DHCP reservation posture audit (`--json`, `--site`)
- `examples/site_health_report.py` — Aggregate read-only site health report (`--json`, `--site`)
- `examples/switch_port_audit.py` — Read-only switch port link-state, PoE, and profile audit (`--json`, `--site`, `--down-only`)
- `examples/ap_radio_audit.py` — Read-only access point and radio channel audit (`--json`, `--site`)
- `scripts/validate_skill.py` — Offline bundle validation
- `examples/dhcp_audit.py` — Read-only DHCP reservation and LAN subnet audit (`--json`, `--site`)
- `examples/diagnostic_triage.py` — Read-only triage snapshot
- `examples/mesh_isolation_audit.py` — AP isolation and wireless uplinks
- `examples/network_check_triage.py` — Offline next steps from Network Check results
- `examples/pcap_helper.py` — Offline capture filter builder
- `examples/incident_timeline.py` — Offline log export windowing
- `examples/acl_vpn_readiness_audit.py` — WAN and VPN policies
- `examples/backup_readiness_audit.py` — Controller version and site count
- `examples/client_roaming_audit.py` — Client RSSI and band
- `examples/client_traffic_audit.py` — Top talkers
- `examples/controller_info_audit.py` — Controller info and counts
- `examples/dhcp_pool_audit.py` — Reservation duplicates
- `examples/firmware_audit_summary.py` — Device firmware summary
- `examples/poe_budget_audit.py` — PoE draw against supplied budgets
- `examples/switch_trunk_audit.py` — Aggregated port link state
- `examples/wan_failover_audit.py` — WAN internet state
- `examples/telemetry_audit.py` — Telemetry counters
- `examples/ssid_security_audit.py` — Offline SSID check
- `examples/vlan_cert_guardrails.py` — Offline VLAN/certificate check
- `examples/cli_profile_audit.py` — Offline CLI profile lint
- `examples/omada_config_diff.py` — Offline snapshot diff
- `tests/test_examples.py` — Validator, `--help`, and fake-controller end-to-end checks
- `CHANGELOG.md` — Summary of skill and repository updates
- `.gitignore` — Ignores credentials, keystores, Python caches, and Omada export files

## Prerequisites

- Python 3.13+ (for `tplink-omada-client` v1.5+; verified against upstream `1.5.15`)
- Network access to the target Omada SDN Controller
- Credentials stored in environment variables or an untracked local/XDG config file (`0600` permissions)

```bash
pip install tplink-omada-client
python3 scripts/check_env.py
python3 scripts/validate_skill.py
python3 examples/dhcp_audit.py --site Default --json
pytest tests/test_examples.py
```
