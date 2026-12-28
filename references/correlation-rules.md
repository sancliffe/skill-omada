# Compound Correlation Rules

| Signal Combination | Compound Hypothesis | Priority | Verification Check |
| :--- | :--- | :--- | :--- |
| `POE-001` + `WIFI-001` / `SW-002` | Power-budget starvation causing switch port/AP flaps | P1 | Compare PoE wattage draw against LLDP/link-flap timestamps |
| `WAN-001` + `switching.poe_util_ratio` drift | Edge/uplink instability compounded by hardware load | P1 | Verify ISP gateway RTT/loss separate from LAN switch errors |
| `DHCP-001` + `WIFI-001` | Lease exhaustion or broadcast congestion degrading roaming | P2 | Check VLAN scope utilization and client reauth/roam counts |
