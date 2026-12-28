# Drift Policy & Alert Contract (JSON)

```json
{
  "schema_version": "1.0.0",
  "thresholds": {
    "wan_loss_pct_max": 2.0,
    "wan_rtt_ms_max": 100.0,
    "poe_util_ratio_max": 0.85,
    "dhcp_util_pct_max": 85.0,
    "wifi_retry_pct_max": 15.0
  },
  "alerts": [
    {
      "metric": "wan.loss_pct",
      "severity": "critical",
      "baseline": 0.2,
      "current": 4.8,
      "threshold": 2.0
    }
  ]
}
```
