# Omada Troubleshooting Playbooks

All live scripts are read-only. If `tplink-omada-client` 1.5.15 does not expose a metric, report `"not checked"`. Redact passwords, tokens, and PSKs before sharing outputs.

## 1. Wi-Fi Clients Dropping While Roaming
- **Evidence:**
  - Script: `examples/roaming_drop_triage.py --json`, `examples/ap_radio_audit.py --json`, `examples/client_roaming_audit.py --json`.
  - Manual UI: Fast roaming (802.11k/v/r) settings, client disconnect/deauth logs, DFS/radar events.
- **Decision Tree:**
  - Weak RSSI (<= -78 dBm) on edge clients -> check AP spacing, transmit power, and band steering.
  - High interference/channel overlap -> inspect channel widths and neighboring APs.
  - Clean RSSI/channels -> inspect client logs and OS/driver roaming behavior.
- **Confirm / Rule Out:** Confirmed by correlated RSSI drops and AP handoff gaps; ruled out if stationary clients and wired hosts are unaffected and RSSI stays strong.

## 2. AP or Switch Going Offline
- **Evidence:**
  - Script: `examples/offline_device_triage.py --json`, `examples/mesh_isolation_audit.py --json`, `examples/poe_port_audit.py --json`, `examples/switch_port_audit.py --down-only --json`.
  - Manual UI: Switch PoE datasheet budget, cable/TDR diagnostics, controller event log.
- **Decision Tree:**
  - Switch port down or PoE inactive -> suspect cabling, link flap, or power budget exhaustion.
  - Switch online, AP isolated/wireless uplink -> suspect uplink drop or mesh fallback.
  - All devices healthy now -> inspect `incident_timeline.py` around last heartbeat miss.
- **Confirm / Rule Out:** Confirmed by power/link state transitions matching outage timestamps; ruled out if PoE draw is within budget and uplink ports remain UP continuously.

## 3. Intermittent Internet Loss
- **Evidence:**
  - Script: `examples/wan_loss_triage.py --json`, `examples/diagnostic_triage.py --json`, `examples/wan_failover_audit.py --json`, `examples/network_check_triage.py --json`.
  - Manual UI: `Tools > Network Check` (after user approval), ISP modem/ONT status, `Insights > Routing Table`.
- **Decision Tree:**
  - WAN port link/internet down -> suspect ISP/ONT/gateway WAN interface.
  - WAN up, high external loss -> suspect upstream transit or DNS resolver.
  - LAN/gateway loss while WAN up -> suspect internal switching, VLAN/DHCP, or firewall/IDS drops (`security_state_audit.py`).
- **Confirm / Rule Out:** Confirmed by WAN state flaps or correlated packet-loss spikes; ruled out if external pings and gateway WAN stay clean while local DNS/DHCP succeeds.
