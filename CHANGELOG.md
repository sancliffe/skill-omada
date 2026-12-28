## Unreleased (Symptom-First Diagnostics & Redaction Upgrade)
- Added `examples/roaming_drop_triage.py`, `examples/offline_device_triage.py`, and `examples/wan_loss_triage.py`.
- Added `redact_text` helper to `examples/_common.py`.
- Rewrote `SKILL.md` for symptom-first triggering and concise routing; expanded `references/diagnostics.md` with playbooks.
- Added faulty-example unit tests in `tests/test_examples.py`.

## Unreleased (Diagnostics & Agent Workflow Upgrade)
- Added `examples/security_state_audit.py` for offline security/IDS/ACL/session-timeout triage.
- Added `examples/triage_decision_tree.py` for deterministic symptom-to-script routing in Antigravity and Gemini.
- Updated `references/diagnostics.md` and `tests/test_examples.py`.

## Unreleased (Troubleshooting Diagnostics and Repairs)

- Added `diagnostic_triage.py`, `mesh_isolation_audit.py`, `network_check_triage.py`, `pcap_helper.py`, `incident_timeline.py`, and `references/diagnostics.md`.
- Fixed scripts that crashed on start (`run_audit` signature, `env_bool`, `OmadaSiteClient` construction, missing `safe_list` import).
- Replaced calls to nonexistent methods and attributes that produced empty or zero results.
- Removed `rogue_ap_audit.py` and `ssid_band_audit.py`: the library has no rogue AP or SSID calls, so both always reported none.
- `poe_budget_audit.py` now takes budgets from `--budget`; `switch_trunk_audit.py` now reports aggregated ports, not LAG groups.
- Removed Markdown wrappers from `.gitignore` and ignored `*.pcap`.

## Unreleased (Client Traffic Audit & safe_dict Helper)

- Added `examples/client_traffic_audit.py` for read-only client RX/TX bandwidth sorting and top-talker summaries.
- Added `safe_dict` helper to `examples/_common.py` and verified AST syntax and mutable-default hygiene across all Python scripts.

## Unreleased (Switch Trunk Audit & safe_list Helper)

- Added `examples/switch_trunk_audit.py` for read-only LAG/trunk member counts, LACP status, and degraded-link reporting.
- Added `safe_list` helper to `examples/_common.py` and verified AST syntax and mutable-default hygiene across all Python scripts.

## Unreleased (WAN Failover Audit & safe_bool Helper)

- Added `examples/wan_failover_audit.py` for read-only WAN uplink health, latency, packet-loss, and multi-WAN failover readiness checks.
- Added `safe_bool` helper to `examples/_common.py` and verified Python AST syntax across all bundle scripts.

## Unreleased (PoE Budget Audit & clamp_pct Helper)

- Added `examples/poe_budget_audit.py` for read-only switch PoE budget tracking and high-load (>=80%) risk reporting.
- Added `clamp_pct` helper to `examples/_common.py` and verified Python AST syntax across all bundle scripts.

## Unreleased (DHCP Pool Audit & safe_str Helper)

- Added `examples/dhcp_pool_audit.py` for read-only DHCP reservation checks, disabled-entry counts, and duplicate IP/MAC detection.
- Added `safe_str` helper to `examples/_common.py` and verified Python AST syntax across all bundle scripts.

## Unreleased (SSID Band Audit & Helper Improvements)

- Added `examples/ssid_band_audit.py` for read-only SSID encryption, guest network isolation, and open-authentication risk checks.
- Added `safe_float` helper to `examples/_common.py` and cleaned any lingering `missing_env_vars` reference in `examples/controller_info_audit.py`.

## Unreleased (Firmware Audit Summary & safe_int Helper)

- Added `examples/firmware_audit_summary.py` for read-only firmware version and upgrade-availability summaries.
- Added `safe_int` helper to `examples/_common.py` and verified zero bare-except or missing-helper issues across examples.

## Unreleased (Repository Optimization v2)

- Added shared `status_name` helper to `examples/_common.py` and adopted it in `examples/telemetry_audit.py`.
- Verified `.gitignore` cleanliness for offline bundle validation.

## Unreleased (Repository Optimization)

- Cleaned `.gitignore` to remove Markdown fence wrappers so `scripts/validate_skill.py` passes.
- Added shared `safe_attr` helper to `examples/_common.py` and deduplicated `_safe_attr` in `examples/rogue_ap_audit.py`.

## Unreleased (Roaming Audit & Backup Readiness)

- Added `examples/client_roaming_audit.py` for read-only wireless client RSSI classification, band inspection, and roaming hygiene checks.
- Added `examples/backup_readiness_audit.py` for read-only controller backup metadata and retention cadence checks.

## Unreleased (Telemetry Gathering)

- Added `examples/telemetry_audit.py` for read-only Omada telemetry collection (devices, switch links, PoE power draw, wireless/wired clients, WAN uplinks) with a `format_prometheus_metrics` helper.

## Unreleased (Gitignore Cleanup & Offline Snapshot Diff)

- Cleaned `.gitignore` to remove Markdown fence wrappers so `scripts/validate_skill.py` passes.
- Added `examples/omada_config_diff.py` for offline JSON snapshot comparison across audit runs.

## Unreleased (Bug Fix, SDN v5.14 Notes & Readiness Audit)

- Fixed `examples/rogue_ap_audit.py` to use `examples/_common.py` (`build_arg_parser` and `run_audit`) instead of missing helper imports.
- Added `examples/acl_vpn_readiness_audit.py` for read-only gateway WAN, VPN policy, and readiness checks.
- Updated `references/cli-commands.md` with Omada SDN v5.14 Layer 3 adoption ports (`29810-29813`), discovery options, and site import compatibility notes.

## Unreleased (SSID Hygiene Audit & CLI Profile Summary Field)

- Added `examples/ssid_security_audit.py` for offline SSID encryption, VLAN isolation, and guest client-isolation checks.
- Improved `examples/cli_profile_audit.py` JSON output with a top-level `ok` boolean field.

## Unreleased (Bug Fix, Clean .gitignore & VLAN/Cert Pre-Flight Checker)

- Fixed `examples/controller_info_audit.py` import bug (`create_site_client` did not exist in `examples/_common.py`; now uses `OmadaSiteClient` + `missing_env_vars`).
- Re-applied `.gitignore` cleanup (removed Markdown fence and heading lines) so `scripts/validate_skill.py` passes.
- Added `examples/vlan_cert_guardrails.py` for offline VLAN ID range/segmentation checks and PEM/PFX/JKS certificate hygiene.

## Unreleased (Gitignore Fix, Controller Audit & Doc 13080 Note)

- Fixed `.gitignore` Markdown heading/fence lines so `scripts/validate_skill.py` passes cleanly.
- Added `examples/controller_info_audit.py` for read-only controller version, `OMADA_VERIFY_SSL`, and device/client summary reporting.
- Updated `references/cli-commands.md` with doc 13080 fetch-status note and `controller_info_audit.py` usage.

## Unreleased (v5.9.9+ CLI Guardrails & Common Helper Consolidation)

- Refactored `examples/rogue_ap_audit.py` to use `examples/_common.py` and removed duplicate `_env_bool`.
- Added `examples/cli_profile_audit.py` for offline auditing of Site/Device CLI Configuration profiles against Omada v5.9.9+ guardrails (doc 13121).
- Updated `references/cli-commands.md` with CLI Configuration precedence, prohibited modules, and note on doc 13080 availability.

# Changelog

## Unreleased (Connection Bugfix, AP Radio Audit, Validator)

- Fixed every example: they passed a URL and password to `OmadaSiteClient` and failed with `TypeError` on connect. They now use `OmadaClient.get_site_client()`.
- Replaced calls to methods that do not exist (`get_clients`, `get_vlans`, `get_wan_ports`, `get_vpn_list`), which `hasattr` guards had turned into zero counts.
- Removed `examples/rogue_ap_audit.py`: the library has no rogue AP scan, so it always reported none.
- Added `examples/ap_radio_audit.py` and `scripts/validate_skill.py`.
- Added end-to-end example tests against a fake controller.
- Removed the Markdown fence from `.gitignore`.
- `firmware_check.py --channel` now defaults to the controller's configured channel.
- Updated `SKILL.md`, `README.md`, and `references/python-api.md`.

## Unreleased (DHCP Audit, Shared Helpers, Tests & Bug Check)

- Added `examples/_common.py` to centralize environment parsing, `OmadaSiteClient` construction, and `--json`/`--site` CLI flags.
- Added `examples/dhcp_audit.py` (`--json`, `--site`) for read-only DHCP reservation and LAN subnet reporting.
- Added `tests/test_examples.py` for AST compile validation and `--help` contract checks.
- Audited all existing example scripts for syntax errors and cleaned `.gitignore` (removing Markdown fence wrappers).
- Updated `SKILL.md` and `README.md`.
