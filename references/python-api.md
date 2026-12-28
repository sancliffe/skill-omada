# `tplink-omada-client` Python API Reference

Async Python patterns for TP-Link Omada SDN Controllers (`1.5.15`, Python 3.13+, `aiohttp >= 3.12.2, <4`).

## Client Lifecycle

```python
import asyncio
import os
from tplink_omada_client import OmadaClient


async def main() -> None:
    async with OmadaClient(
        os.environ["OMADA_URL"],
        os.environ["OMADA_USERNAME"],
        os.environ["OMADA_PASSWORD"],
    ) as controller:
        client = await controller.get_site_client(os.environ.get("OMADA_SITE", "Default"))
        devices = await client.get_devices()
        for device in devices:
            print(device.name, device.model, device.mac)


if __name__ == "__main__":
    asyncio.run(main())
```

## Modules & Typed Workflows

- Core submodules in `tplink_omada_client`: `clients`, `definitions`, `devices`, `exceptions`, `networks`, `omadaapiconnection`, `omadaclient`, `omadasiteclient`, `topology`, `vlans`, `vpn`.
- Use `examples/topology_summary.py` (`--json` and `--site`) for read-only site/device/client/topology counts.
- Use `examples/poe_port_audit.py` (`--json` and `--site`) to audit switch/PoE device status without mutating state.
- Use `examples/client_diagnostics.py` (`--json`, `--site`, and `--wireless-only`) to inspect active and known clients.
- Inspect existing VLANs and preview changes before applying typed `VlanCreate` / `VlanUpdate` requests.
- Require explicit user confirmation prior to live mutations.
