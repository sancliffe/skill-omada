omada-controller
Manage and automate TP-Link Omada SDN Controllers (OC200, OC300, Software Controller) using the tplink-omada-client Python library and omada CLI. Use when the user asks to query Omada devices, clients, ports, or VLANs, target or configure controllers, manage HTTPS certificates, trigger firmware updates, or write Python scripts using tplink-omada-client.

Instructions
omada-controller
Interact with TP-Link Omada SDN Controllers using tplink-omada-client (async Python API and omada CLI).

When to Use
Listing or inspecting Omada devices (APs, gateways, switches) and connected clients
Checking switch port status, AP LAN ports, or gateway WAN port controls
Creating, updating, previewing, or deleting VLANs with typed requests
Targeting controllers, managing multi-site setups, or uploading HTTPS certificates (PEM or JKS)
Checking firmware status or initiating controller-supported updates
Steps
Verify the Python environment meets version requirements (pip install tplink-omada-client; v1.5+ targets Python 3.13+).
Prefer the omada CLI for quick read-only checks and controller targeting before writing automation scripts (see references/cli-commands.md):
Target a controller: omada -t NAME target --url https://your.omada.controller.here --user admin --password password --site MySite --set-default
List devices: omada devices
Store controller URLs, usernames, and passwords in environment variables or a local config file outside version control.
For programmatic automation, use OmadaSiteClient and typed helpers from tplink_omada_client (such as vlans, VlanCreate, VlanUpdate, and preview helpers) inside async Python code.
For certificate updates, use omada set-certificate fullchain.pem --key-file privkey.pem for PEM chains or --format JKS for Java keystores.
Gotchas
Never commit omada.cfg or credential files to version control; they store secrets in plain text.
In INI config files, escape literal percent signs in passwords as %%.
Firmware update requests on software controllers or restricted devices can be rejected by the controller; verify progress in the Omada UI.
Keep tplink-omada-client separate from the unrelated omada-client package on PyPI.s