# Diagnostic Evidence Contract (JSON)

Every diagnostic bundle produced by `scripts/collect_diagnostics.py` conforms to this structure:

```json
{
  "schema_version": "1.0.0",
  "collected_at": "2026-12-27T00:00:00Z",
  "site": "Default",
  "symptom": "wan_loss",
  "mode": "fixture",
  "checks": {
    "wan": {},
    "switching": {},
    "wireless": {},
    "dhcp": {}
  },
  "findings": [
    {
      "id": "WAN-001",
      "severity": "high",
      "confidence": 0.85,
      "title": "Elevated WAN packet loss",
      "evidence": "loss_pct=4.5, rtt_ms=92",
      "recommended_action": "Verify ISP handoff and capture traceroute/MTR"
    }
  ]
}
```
