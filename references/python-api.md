#### `references/python-api.md`

```markdown
# `tplink-omada-client` Python API Reference

Async Python patterns for TP-Link Omada SDN Controllers.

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