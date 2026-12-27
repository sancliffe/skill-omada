# `omada` CLI Reference

Command-line workflows for TP-Link Omada SDN Controllers via `tplink-omada-client`.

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

- Use `-t NAME` to switch between controller profiles or multi-site targets.
- Keep `tplink-omada-client` separate from the unrelated `omada-client` package on PyPI.

## Inspection & Firmware

```bash
omada devices
```

Check controller/site status and verify any firmware update actions in the Omada UI.

## Certificates

```bash
# PEM chain
omada set-certificate fullchain.pem --key-file privkey.pem

# Java KeyStore (JKS)
omada set-certificate keystore.jks --format JKS
```

## Safety & Caveats

- Escape literal `%` in INI config files as `%%`.
- XDG config paths may be used by newer `1.5.x` releases; keep local configs and credentials untracked.
- Confirm mutations before running; software controllers or restricted devices may reject automated firmware updates.
