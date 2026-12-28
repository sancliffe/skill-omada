# `omada` CLI Reference

Command-line workflows for TP-Link Omada SDN Controllers via `tplink-omada-client` (`1.5.15`, Python 3.13+, Omada 6.2/6.3 and XDG config support).

## Setup & Targeting

```bash
pip install tplink-omada-client
omada -t NAME target \
  --url https://your.omada.controller.here \
  --user "$OMADA_USERNAME" \
  --password "$OMADA_PASSWORD" \
  --site Default \
  --set-default
```

- Use `-t NAME` to switch between controller profiles or multi-site targets (`omada targets` lists configured profiles).
- Keep `tplink-omada-client` separate from the unrelated `omada-client` package on PyPI.
- Config files use `0600` permissions (new directories `0700`); preserved CLI passwords avoid re-escaping issues on later runs.

## Read-Only Inspection & Firmware

```bash
omada devices
omada switches
omada poe DEVICE -p PORT   # read-only without --on/--off
omada clients
omada known-clients
omada topology
omada firmware --channel 0 --release-notes
```

- Check controller/site status and verify any firmware rollout actions in the Omada UI.
- `--channel 0` and `--release-notes` apply to Omada 6.3+ workflows where supported.

## VLAN Preview & Apply

```bash
# Preview only (default)
omada vlan create ...

# Apply after explicit user confirmation
omada vlan create ... --apply
```

## Certificates

```bash
# PEM chain
omada set-certificate fullchain.pem --key-file privkey.pem

# PFX archive (interactive password prompt as needed)
omada set-certificate bundle.pfx

# Java KeyStore (JKS)
omada set-certificate keystore.jks --format JKS
```

## Safety & Caveats

- Escape literal `%` in INI config files as `%%`; literal passwords entered at a prompt do not need escaping.
- Keep local XDG/INI configs and credentials untracked.
- Confirm mutations before running; software controllers or restricted devices may reject automated firmware updates.

## Omada Controller CLI Configuration Profiles (v5.9.9+ / Doc 13121)

- Supports **Site CLI** (all compatible switches on the site) and **Device CLI** (selected switches with `%var%` template variables).
- Application precedence on adoption or firmware upgrade: **GUI -> Site CLI -> Device CLI** (last applied wins on conflict).
- Avoid configuring VLANs, VLAN interfaces, IP addresses, ACLs, or prohibited/non-effective modules (Protocol VLAN, L2PT, ERPS, MAC/IP/IPv6 ACL, IMPB, DHCPv4/v6 Filter, DoS Defend) via CLI profiles.
- Use `python3 examples/cli_profile_audit.py <profile.txt> --type site|device --json` to lint profiles offline before applying.

- Note on Omada Doc 13080: Automated browsing returned a fetch error (`URL_FETCH_STATUS_MISC_ERROR`) for `https://support.omadanetworks.com/ca/document/13080/`; verify that reference manually if needed.
- Use `python3 examples/controller_info_audit.py --json` for a quick controller/SSL/inventory check.

## Omada SDN Controller v5.14 Discovery & Layer 3 Notes

- Layer 3 adoption ports: TCP/UDP `29810-29813` (verify firewall/NAT rules before cross-subnet adoption).
- Discovery methods across VLANs/subnets: Controller Inform URL, Omada Discovery Utility, or DHCP Option 138.
- Site migration/import (v5.13.11.41+): match the first three version segments (`Major.Minor.Patch`).
