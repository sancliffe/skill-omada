# Active Troubleshooting

`tplink-omada-client` 1.5.15 has no calls for Network Check, Packet Capture, Terminal, logs, insights, or attack-defense/IDS state. Those steps are done by a person in the Omada UI. The scripts here prepare them or interpret what was found.

## Guardrails

- Start read-only. The live scripts only read.
- Ask the user before high-count pings, captures on several APs, or any Terminal/CLI session.
- Redact passwords, tokens and PSKs before sharing output or exports. Reports include MAC addresses, IPs and client names.

## Triage order

1. `python3 examples/diagnostic_triage.py --json`
2. Pick the branch below.

| Symptom | Check | Then |
| --- | --- | --- |
| AP offline or isolated | `mesh_isolation_audit.py` | Uplink, PoE (`poe_port_audit.py`), then mesh settings in the UI |
| Slow or lossy | Network Check, then `network_check_triage.py` | Follow its next step |
| DHCP, DNS, portal, VoIP faults | `pcap_helper.py`, then Packet Capture | Open the `.pcap` in Wireshark |
| Intermittent outage | Save Events/Alerts as CSV or JSON, then `incident_timeline.py` | Compare categories around the time |
| Traffic wrongly blocked, sessions dropping | `security_state_audit.py` + UI: Attack Defense, IDS/IPS lists, session timeouts | Confirm the matching event before changing a rule |
| Unclear starting point | `triage_decision_tree.py --symptom <key> --json` | Execute the listed read-only checks first |
| Behavior differs from GUI config | `cli_profile_audit.py` on the Site/Device CLI profile | See precedence in `cli-commands.md` |

## Tool limits (TP-Link FAQ, controller v5.9 to v6)

Source: https://support.omadanetworks.com/uk/document/13194/

- Packet Capture: 68-1000 bytes per packet, 1-300 seconds; file kept 10 minutes, at most 3 downloads.
- AP capture works from controller v5.9. Gateway and switch capture needs Omada Pro; switches capture only CPU-bound packets.
- 802.11 air-interface capture is not supported.

## Terminal pre-checks

Before a Terminal session or CLI profile change: record the current state (`switch_port_audit.py --json`), note which profiles the controller pushes, and have a way back in if the management VLAN or uplink changes.

## Still manual

Radar/DFS events, ARP connectivity detection targets, routing table, port forwarding status, threat management.
