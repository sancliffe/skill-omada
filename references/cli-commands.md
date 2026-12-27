# `omada` CLI Reference

Command-line workflows for TP-Link Omada SDN Controllers via `tplink-omada-client`.

## Setup & Targeting
```bash
pip install tplink-omada-client
omada -t NAME target \
  --url [https://your.omada.controller.here](https://your.omada.controller.here) \
  --user "$OMADA_USERNAME" \
  --password "$OMADA_PASSWORD" \
  --site Default \
  --set-default