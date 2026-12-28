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
