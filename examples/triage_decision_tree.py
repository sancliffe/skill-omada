"""Deterministic troubleshooting decision-tree builder for Gemini & Antigravity workflows."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _common import emit_json

PLAYBOOKS: dict[str, dict[str, Any]] = {
    "ap-offline": {
        "first_scripts": ["diagnostic_triage.py --json", "mesh_isolation_audit.py --json", "poe_port_audit.py --json"],
        "ui_checks": ["Devices > AP > Uplink/Mesh", "Logs > Events (PoE overload / DFS radar)"],
        "decision_rule": "If PoE power is exhausted or port is down, fix physical/PoE budget first; if wired uplink is healthy, check mesh hop & ARP connectivity target.",
    },
    "packet-loss": {
        "first_scripts": ["diagnostic_triage.py --json", "network_check_triage.py --json", "switch_port_audit.py --json"],
        "ui_checks": ["Tools > Network Check (Ping/Traceroute)", "Insights > Routing Table"],
        "decision_rule": "If AP-to-client RTT is clean but gateway ping drops, inspect trunk PVID, duplex/errors, and WAN failover before changing Wi-Fi channels.",
    },
    "dhcp-dns-portal": {
        "first_scripts": ["dhcp_audit.py --json", "dhcp_pool_audit.py --json", "pcap_helper.py --json"],
        "ui_checks": ["Tools > Packet Capture (<=1000B, 10m/3-download limit)", "Wireshark DHCP/DNS/HTTP filters"],
        "decision_rule": "Verify VLAN tagging and DHCP pool exhaustion first; capture filtered ARP/BOOTP/DNS frames only after confirming scope.",
    },
    "intermittent-outage": {
        "first_scripts": ["diagnostic_triage.py --json", "incident_timeline.py --json", "wan_failover_audit.py --json"],
        "ui_checks": ["Logs > Alerts & Events export (CSV/JSON)", "Insights > Past Connections"],
        "decision_rule": "Align client disconnects with WAN state transitions, firmware/provisioning events, and roaming handoffs.",
    },
    "blocked-traffic": {
        "first_scripts": ["acl_vpn_readiness_audit.py --json", "security_state_audit.py --json", "cli_profile_audit.py --json"],
        "ui_checks": ["Attack Defense", "IDS/IPS block/allow/suppression", "Device/Site CLI overrides"],
        "decision_rule": "Confirm matching deny/IDS event and CLI-vs-GUI precedence before mutating firewall or suppression rules.",
    },
}


def build_plan(symptom: str) -> dict[str, Any]:
    key = symptom.strip().lower()
    entry = PLAYBOOKS.get(key)
    if entry is None:
        return {
            "symptom": symptom,
            "supported_symptoms": sorted(PLAYBOOKS.keys()),
            "fallback": ["diagnostic_triage.py --json", "site_health_report.py --json"],
        }
    return {
        "symptom": key,
        "read_only": True,
        "requires_confirmation_for_active_tests": True,
        **entry,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build a read-only Omada troubleshooting decision plan.")
    parser.add_argument("--symptom", default="packet-loss", choices=sorted(PLAYBOOKS.keys()), help="Observed symptom.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = parser.parse_args(argv)
    plan = build_plan(args.symptom)
    if args.json:
        emit_json(plan)
    else:
        print(json.dumps(plan, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
