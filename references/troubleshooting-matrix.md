# Omada Troubleshooting Decision Matrix

| Symptom | Primary Evidence to Gather | Leading Hypothesis | Decision / Next Action |
| :--- | :--- | :--- | :--- |
| Intermittent WAN drops | WAN loss %, gateway RTT, ISP/failover logs | Upstream ISP congestion or MTU/PPPoE flap | Capture 5-min ping/loss baseline; check failover policy before switching primary WAN |
| Client disconnects / bad roaming | RSSI, SNR, retry %, band, roam reason codes | Sticky client or co-channel interference | Compare adjacent AP channels & min-RSSI thresholds; avoid disabling 802.11r blindly |
| AP offline / isolated | Switch port PoE watts, LLDP/link state, cable diag | PoE budget cap or bad patch/SFP | Check total PoE draw; test port with known-good cable or lower-draw profile |
| Slow LAN / VLAN leaks | Trunk native/tagged VLANs, MAC table, ACL hits | Misaligned trunk allowlist or broadcast storm | Diff current vs. baseline config snapshot; isolate offending port |
| No IP / DHCP timeouts | Pool utilization %, lease count, DHCP snooping | Scope exhaustion or rogue/relay drop | Expand pool or verify relay/VLAN interface before restarting services |
