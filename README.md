# omada-controller

Read-only diagnostics for TP-Link Omada SDN Controllers, packaged as an agent skill for Google Antigravity and Gemini CLI.

## Install
```bash
pip install tplink-omada-client          # Python 3.13+
python3 scripts/install.py --project /path/to/project   # .agents/skills, read by both tools
python3 scripts/install.py --target antigravity         # global: ~/.gemini/config/skills
python3 scripts/install.py --target gemini-cli          # global: ~/.gemini/skills
```

## Use
```bash
export OMADA_URL=https://controller.example OMADA_USERNAME=viewer OMADA_PASSWORD=...
python3 scripts/collect_diagnostics.py --symptom offline_ap --out before.json
```
A controller account with a view-only role is enough for diagnostics. See `references/agent-workflow.md`.

## Scripts
- `scripts/collect_diagnostics.py`: Live evidence bundle with ranked findings
- `scripts/bundle_diff.py`: Before/after comparison
- `scripts/drift_guard.py`: Threshold check
- `scripts/export_handoff_pack.py`: Redacted Markdown and JSON handoff
- `scripts/site_onboarding.py`: Site plan from a snapshot file
- `scripts/install.py`: Install for Antigravity or Gemini CLI
- `scripts/check_env.py`: Environment check
- `scripts/validate_skill.py`: Bundle validation

## Examples
- `examples/acl_vpn_readiness_audit.py`: Read-only gateway WAN and VPN policy readiness audit (ACL rules are not exposed by the library).
- `examples/ap_radio_audit.py`: Read-only Omada access point and radio channel audit.
- `examples/backup_readiness_audit.py`: Read-only controller version and site count for backup planning (backup files are not inspected).
- `examples/cli_profile_audit.py`: Read-only CLI Configuration profile & GUI-conflict audit for Omada SDN (v5.9.9+).
- `examples/client_diagnostics.py`: Read-only Omada active and known client diagnostics.
- `examples/client_roaming_audit.py`: Read-only wireless client RSSI and band snapshot (roaming history is not exposed).
- `examples/client_traffic_audit.py`: Read-only top talkers by client traffic volume.
- `examples/controller_info_audit.py`: Read-only controller version, TLS verification setting, and inventory counts.
- `examples/dhcp_audit.py`: Read-only Omada DHCP reservation audit.
- `examples/dhcp_pool_audit.py`: Read-only DHCP reservation hygiene: disabled entries and duplicate IP/MACs (not pool usage).
- `examples/diagnostic_bundle_triage.py`: Example: Render a concise markdown triage report from a diagnostic bundle.
- `examples/diagnostic_triage.py`: Read-only site triage snapshot: degraded devices, WAN state, weak clients, next manual checks.
- `examples/firmware_audit_summary.py`: Read-only device firmware versions and upgrade availability.
- `examples/firmware_check.py`: Read-only Omada device and controller firmware check.
- `examples/handoff_pack_demo.py`: Demo: Build a sanitized handoff pack from sample data.
- `examples/incident_timeline.py`: Offline: cut a saved log export (CSV, or a JSON list) to a window around an incident and tag each row.
- `examples/list_devices.py`: Read-only Omada device inventory.
- `examples/mesh_isolation_audit.py`: Read-only AP isolation, missed-heartbeat, and wireless-uplink check.
- `examples/network_check_triage.py`: Offline decision helper for results you read from Tools > Network Check. It sends no traffic.
- `examples/offline_device_triage.py`: Read-only triage for APs or switches going offline or isolating on Omada SDN.
- `examples/omada_config_diff.py`: Offline JSON snapshot diff helper for Omada read-only audit outputs.
- `examples/pcap_helper.py`: Offline packet-capture filter builder for Tools > Packet Capture. It does not start a capture.
- `examples/poe_budget_audit.py`: Read-only per-switch PoE draw. The library exposes no budget, so pass it with --budget.
- `examples/poe_port_audit.py`: Read-only Omada switch PoE port audit.
- `examples/roaming_drop_triage.py`: Read-only triage for Wi-Fi clients dropping while roaming on Omada SDN.
- `examples/security_state_audit.py`: Offline/export security, ACL, IDS/IPS, and session-timeout triage helper.
- `examples/site_health_report.py`: Read-only Omada site health snapshot.
- `examples/site_onboarding_report.py`: Render a concise Markdown summary from site discovery or onboarding output.
- `examples/ssid_security_audit.py`: Offline SSID & wireless segmentation hygiene checker for Omada SDN.
- `examples/switch_port_audit.py`: Read-only Omada switch port link-state, PoE, and profile audit.
- `examples/switch_trunk_audit.py`: Read-only list of switch ports configured for link aggregation, with link state.
- `examples/telemetry_audit.py`: Read-only Omada telemetry gathering for devices, PoE, clients, and WAN metrics.
- `examples/topology_summary.py`: Read-only Omada topology, device, and client count summary.
- `examples/triage_decision_tree.py`: Deterministic troubleshooting decision-tree builder for Gemini & Antigravity workflows.
- `examples/vlan_audit.py`: Read-only Omada VLAN and LAN network audit.
- `examples/vlan_cert_guardrails.py`: Offline pre-flight checks for Omada VLAN IDs and certificate bundle hygiene.
- `examples/wan_failover_audit.py`: Read-only WAN port link and internet state (latency and loss are not exposed).
- `examples/wan_loss_triage.py`: Read-only triage for intermittent internet loss on Omada SDN gateways.
- `examples/wan_vpn_audit.py`: Read-only Omada WAN, VPN, and DHCP reservation audit.

## Test
```bash
pip install pytest
python3 scripts/validate_skill.py
pytest tests
```
