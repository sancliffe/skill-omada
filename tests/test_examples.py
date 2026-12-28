"""Validator, --help, and fake-controller end-to-end checks."""

from __future__ import annotations

import json
import pathlib
import runpy
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXAMPLES = sorted(p for p in (ROOT / "examples").glob("*.py") if p.name != "_common.py")


def test_validator() -> None:
    res = subprocess.run([sys.executable, str(ROOT / "scripts/validate_skill.py")], capture_output=True, text=True)
    assert res.returncode == 0, res.stdout + res.stderr


@pytest.mark.parametrize("script", EXAMPLES, ids=lambda p: p.stem)
def test_help(script: pathlib.Path) -> None:
    res = subprocess.run([sys.executable, str(script), "--help"], capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
    assert "--json" in res.stdout and "--site" in res.stdout


AP, SW, GW = "AA-00-00-00-00-01", "AA-00-00-00-00-02", "AA-00-00-00-00-03"
CLIENT = {"mac": "BB-00-00-00-00-01", "name": "laptop", "wireless": True, "ssid": "home", "ip": "10.0.0.9"}


def _device(mac: str, kind: str, name: str) -> dict:
    return {"mac": mac, "type": kind, "name": name, "model": name, "statusCategory": 1,
            "status": 14, "firmwareVersion": "1.0", "needUpgrade": kind == "ap", "ip": "10.0.0.2"}


def _page(rows: list) -> dict:
    return {"data": rows, "totalRows": len(rows), "currentSize": 100}


async def _fake(self, method, url, params=None, json=None, data=None):
    """Answer the controller's HTTP calls; everything above this is the real library."""
    await self._get_session()  # the real method does this; __aexit__ relies on it
    path = url.split("?")[0]
    ends = path.endswith
    if ends("/api/info"):
        return {"controllerVer": "6.2.10.1", "omadacId": "cid", "type": 1}
    if ends("/login"):
        return {"token": "t"}
    if ends("/users/current"):
        return {"privilege": {"sites": [{"name": "Default", "key": "s1"}]}}
    if ends("/devices"):
        return [_device(AP, "ap", "ap1"), _device(SW, "switch", "sw1"), _device(GW, "gateway", "gw1")]
    if ends("/clients"):
        return _page([CLIENT])
    if ends("/topology"):
        return {"topologyArray": [{}]}
    if ends(f"/switches/{SW}/ports"):
        return [{"port": 1, "profileName": "All", "disable": False, "poe": 1, "supportPoe": True,
                 "portStatus": {"linkStatus": 1, "linkSpeed": 3, "poe": True, "poePower": 4.2}}]
    if ends(f"/gateways/{GW}"):
        return {**_device(GW, "gateway", "gw1"),
                "portStats": [{"port": 1, "name": "WAN1", "mode": 0, "status": 1, "internetState": 1}]}
    if ends(f"/eaps/{AP}/channelInfo"):
        return {"data": [{"band": "2.4G", "channelList": [{"value": 1, "channelValue": 1, "freq": 2412}]},
                         {"band": "5G", "channelList": [{"value": 3, "channelValue": 44, "freq": 5220}]}]}
    if ends(f"/eaps/{AP}"):
        return {**_device(AP, "ap", "ap1"),
                "radioSetting2g": {"radioEnable": True, "channel": 0, "channelWidth": "4"},
                "radioSetting5g": {"radioEnable": True, "channel": 3, "channelWidth": "5"},
                "wp5g": {"actualChannel": "44 / 5220MHz", "bandWidth": "80MHz", "interUtil": 2}}
    if "lan-networks" in path or ends("/lan/networks"):
        rows = [{"id": "n1", "name": "LAN", "purpose": "interface", "vlan": 1}]
        return _page(rows)
    if "dhcp" in path:
        return _page([{"id": "r1", "mac": CLIENT["mac"], "ip": "10.0.0.9", "clientName": "laptop", "netName": "LAN"}])
    if "vpn/" in path:
        return {"data": [{"id": path[-4:], "name": "v", "status": True, "vpnType": 4}]}
    if ends("/anon/controllerType"):
        return {"type": "software_controller"}
    if ends("updateInfo"):
        return {"software": {"upgrade": False, "currentVersion": "6.2.10.1"}}
    raise AssertionError(f"unexpected request {method} {path}")


@pytest.mark.parametrize("script", EXAMPLES, ids=lambda p: p.stem)
def test_end_to_end(script, monkeypatch, capsys) -> None:
    connection = pytest.importorskip("tplink_omada_client.omadaapiconnection")
    monkeypatch.setattr(connection.OmadaApiConnection, "_do_request", _fake)
    monkeypatch.setenv("OMADA_URL", "https://omada.invalid")
    monkeypatch.setenv("OMADA_USERNAME", "u")
    monkeypatch.setenv("OMADA_PASSWORD", "p")
    monkeypatch.delenv("OMADA_SITE", raising=False)
    monkeypatch.delitem(sys.modules, "_common", raising=False)

    main = runpy.run_path(str(script))["main"]
    assert main(["--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["site"] == "Default"
    assert main([]) == 0
    assert main(["--site", "nope"]) == 1
    if script.stem == "ap_radio_audit":
        radios = payload["access_points"][0]["radios"]
        assert [r["configured_channel"] for r in radios] == ["auto", 44]
