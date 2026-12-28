# Workflow: Evidence Collection Checklist

Collect these artifacts before opening a ticket or modifying Omada configuration:

- **Controller & Site Baseline:** Controller version, uptime, active site ID, NTP sync status, recent audit/alert log window.
- **WAN & Routing:** Interface link status, packet loss %, latency/jitter, ISP gateway ARP/ICMP reachability, VPN tunnel state.
- **Switching & Power:** Port link up/down flaps, duplex mismatches, trunk VLAN allowlists, PoE allocated vs. available watts.
- **Wireless & Roaming:** Channel utilization, interference/noise floor, TX retries, 2.4/5/6 GHz band steering, fast-roaming (802.11r/k/v) events.
- **IP Services:** DHCP scope utilization %, lease conflicts, DNS resolver response times, ACL/firewall hit counters.
