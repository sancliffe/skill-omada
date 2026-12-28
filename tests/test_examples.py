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
OFFLINE = {"cli_profile_audit", "omada_config_diff", "ssid_security_audit", "vlan_cert_guardrails",
           "pcap_helper", "network_check_triage", "incident_timeline", "security_state_audit", "triage_decision_tree"}
# Sample-data demos with no options.
DEMOS = {"diagnostic_bundle_triage", "handoff_pack_demo", "site_onboarding_report"}
EXAMPLES = [p for p in EXAMPLES if p.stem not in DEMOS]
LIVE = [p for p in EXAMPLES if p.stem not in OFFLINE]


def test_validator() -> None:
    res = subprocess.run([sys.executable, str(ROOT / "scripts/validate_skill.py")], capture_output=True, text=True)
    assert res.returncode == 0, res.stdout + res.stderr


@pytest.mark.parametrize("script", EXAMPLES, ids=lambda p: p.stem)
def test_help(script: pathlib.Path) -> None:
    res = subprocess.run([sys.executable, str(script), "--help"], capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
    assert "--json" in res.stdout
    assert ("--site" in res.stdout) == (script.stem not in OFFLINE)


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


@pytest.mark.parametrize("script", LIVE, ids=lambda p: p.stem)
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
    expected = {"acl_vpn_readiness_audit": ("vpn_policy_count", 3), "poe_budget_audit": ("switch_count", 1),
                "wan_failover_audit": ("healthy_wan_count", 1), "telemetry_audit": ("poe_total_power_w", 4.2),
                "firmware_audit_summary": ("upgrade_available_count", 1), "mesh_isolation_audit": ("ap_count", 1),
                "controller_info_audit": ("connected_client_count", 1)}
    if script.stem in expected:
        key, value = expected[script.stem]
        assert payload[key] == value


def _load(name: str) -> dict:
    return runpy.run_path(str(ROOT / "examples" / f"{name}.py"))


def test_pcap_filter_and_limits(capsys) -> None:
    main = _load("pcap_helper")["main"]
    assert main(["--symptom", "dhcp", "--mac", "AA-BB-CC-DD-EE-FF", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["filter"] == "(udp port 67 or udp port 68) and ether host aa:bb:cc:dd:ee:ff"
    for bad in (["--packet-size", "1001"], ["--duration", "301"], ["--host", "1.1.1.1 or tcp"]):
        with pytest.raises(SystemExit):
            main(bad)


def test_network_check_branches() -> None:
    triage = _load("network_check_triage")["triage"]
    assert "trunk" in triage(20, 0, None, None)[0]
    assert "RSSI" in triage(0, 20, None, None)[0]
    assert "No results" in triage(None, None, None, None)[0]


def test_incident_timeline(tmp_path, capsys) -> None:
    export = tmp_path / "events.csv"
    export.write_text("when,msg\n2026-01-01T10:05:00+00:00,DHCP pool exhausted\n"
                      "2026-01-01T12:00:00+00:00,later\nbad,row\n", encoding="utf-8")
    main = _load("incident_timeline")["main"]
    assert main([str(export), "--at", "2026-01-01T05:00:00-05:00", "--time-field", "when", "--json"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert (report["event_count"], report["unparsed_rows"]) == (1, 1)
    assert report["events"][0]["categories"] == ["dhcp"]
    assert main([str(export), "--at", "2026-01-01T10:00:00Z", "--time-field", "nope"]) == 2


def test_new_diagnostic_faulty_examples() -> None:
    roaming = runpy.run_path(str(ROOT / "examples/roaming_drop_triage.py"))
    r_out = roaming["analyze_wireless_clients"]([
        {"name": "phone", "mac": "aa:bb:cc:dd:ee:01", "ap": "ap-hall", "band": "5GHz-1", "rssi": -85},
    ])
    assert r_out["roaming_drop_candidates"] == 1
    assert "802.11k/v/r fast-roaming transition history" in r_out["not_checked"]

    offline = runpy.run_path(str(ROOT / "examples/offline_device_triage.py"))
    o_out = offline["summarize_device_health"](
        [{"name": "ap-patio", "type": "ap", "mac": "aa:bb:cc:dd:ee:02", "category": "ISOLATED"}],
        [{"switch": "sw1", "port": 3, "supports_poe": True, "poe_active": False}],
    )
    assert o_out["offline_count"] == 1
    assert o_out["poe_inactive_count"] == 1

    wan = runpy.run_path(str(ROOT / "examples/wan_loss_triage.py"))
    w_out = wan["assess_wan_ports"]([
        {"gateway": "gw1", "port": "WAN1", "link": "LINK_DOWN", "internet_connected": False},
    ])
    assert w_out["offline_wan_count"] == 1
    assert w_out["failover_ready"] is False
