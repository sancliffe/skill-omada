# `tplink-omada-client` Python API Reference

Async Python patterns for TP-Link Omada SDN Controllers (`release/v1.5.15`, Python 3.13+).

## Client Lifecycle

```python
import asyncio
import os
from tplink_omada_client import OmadaSiteClient


async def main() -> None:
    async with OmadaSiteClient(
        url=os.environ["OMADA_URL"],
        username=os.environ["OMADA_USERNAME"],
        password=os.environ["OMADA_PASSWORD"],
        site=os.environ.get("OMADA_SITE", "Default"),
    ) as client:
        devices = await client.get_devices()
        for device in devices:
            print(device.name, device.model, device.mac)


if __name__ == "__main__":
    asyncio.run(main())
```

## VLAN & Telemetry Notes

- Inspect existing VLANs and preview changes before applying typed `VlanCreate` / `VlanUpdate` requests.
- Verify exact submodule exports against the installed `tplink-omada-client` v1.5+ release (such as topology, AP radio controls, DHCP reservations, Open API v2 known clients, and guarded VLAN helpers).
- Require explicit user confirmation prior to live mutations.
