# VLAN Guardrails & Certificate Notes

Operational guardrails for TP-Link Omada SDN changes via `tplink-omada-client` and the `omada` CLI.

## VLAN Preview & Scope Gate

- `omada vlan create` previews changes by default and requires `--apply` to mutate controller state.
- Switch/gateway VLAN creation (`application=0`) does not automatically configure routing, DHCP scopes, SSIDs, or port profiles.
- Treat routed LAN, inter-VLAN firewall, and DHCP changes as a separate validation gate with explicit confirmation.

## Certificate Handling

- **PEM:** Provide both the full chain and `--key-file`.
- **PFX:** Expect interactive password prompts rather than hardcoding secrets in shell history or scripts.
- **JKS:** Pass `--format JKS` and keep keystore files (`*.jks`, `*.pfx`) gitignored.
