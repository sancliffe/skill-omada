# Workflow: Omada Incident Triage

## Inputs
- `site`: Target Omada site name (default: `Default`)
- `symptom`: Brief description (e.g., `wan_loss`, `roaming_drop`, `poe_overload`, `dhcp_exhaustion`, `offline_ap`)
- `bundle_path`: Optional path to an existing JSON diagnostic snapshot

## Steps
1. **Scope & Safety Check**
   - Confirm whether live controller queries are permitted or if offline fixture/bundle analysis is required.
   - Enforce read-only mode.
2. **Evidence Acquisition**
   - Execute `python3 scripts/collect_diagnostics.py --site <site> --symptom <symptom> --out /tmp/omada_diag.json` (or `--fixture` for offline verification).
3. **Correlate Layers**
   - Layer 1/2: Switch port CRC/err_disabled, PoE draw vs. budget, AP uplink speed, mesh isolation.
   - Layer 3: WAN gateway RTT/loss, failover state, DHCP pool utilization, DNS/ARP anomalies.
   - Layer 7: Client RSSI/SNR, retry rates, roaming handoff timestamps, captive/auth failures.
4. **Synthesize Decision**
   - Rank root-cause hypotheses with confidence scores and cite exact counters/timestamps.
   - Provide one reversible verification step before any config change.
