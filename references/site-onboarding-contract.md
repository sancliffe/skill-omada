# Site Onboarding & Discovery Contract (JSON)

```json
{
  "schema_version": "1.0.0",
  "generated_at": "2026-12-27T00:00:00Z",
  "site": "Branch-01",
  "mode": "onboard",
  "read_only": true,
  "profile": {
    "controller_reachable": true,
    "ntp_synced": true,
    "management_vlan": 10,
    "wan_count": 2,
    "switch_count": 1,
    "ap_count": 2,
    "poe_headroom_w": 38.0,
    "backup_enabled": false
  },
  "readiness_gaps": [
    {
      "id": "ONB-BACKUP-01",
      "severity": "medium",
      "detail": "Automated controller backup is not enabled",
      "remediation": "Enable scheduled config backups before adopting production devices"
    }
  ],
  "onboarding_plan": [
    {
      "step": 1,
      "phase": "preflight",
      "action": "Verify controller NTP, DNS, and Inform/management reachability",
      "reversible": true
    }
  ]
}
```
