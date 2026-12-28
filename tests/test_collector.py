"""Live collector against the fake controller, plus the failure cases that used to return sample data."""

from __future__ import annotations

import json
import pathlib
import runpy
import subprocess
import sys

import pytest

from test_examples import ROOT, _fake

sys.path.insert(0, str(ROOT / "scripts"))
from drift_guard import evaluate_drift  # noqa: E402
from _redact import redact_obj  # noqa: E402


def _run(script: str, *args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ROOT / "scripts" / script), *args],
                          capture_output=True, text=True, env=env or {"PATH": ""})


def test_no_credentials_means_no_data() -> None:
    res = _run("collect_diagnostics.py")
    assert res.returncode == 2 and res.stdout == ""
    assert _run("site_onboarding.py").returncode == 2


def test_live_bundle(monkeypatch, capsys) -> None:
    connection = pytest.importorskip("tplink_omada_client.omadaapiconnection")
    monkeypatch.setattr(connection.OmadaApiConnection, "_do_request", _fake)
    for key, value in (("OMADA_URL", "https://omada.invalid"), ("OMADA_USERNAME", "u"), ("OMADA_PASSWORD", "p")):
        monkeypatch.setenv(key, value)
    monkeypatch.delenv("OMADA_SITE", raising=False)
    main = runpy.run_path(str(ROOT / "scripts/collect_diagnostics.py"))["main"]
    assert main(["--poe-budget", "sw1=4.5"]) == 0
    bundle = json.loads(capsys.readouterr().out)
    assert bundle["mode"] == "live"
    assert "wan.loss_pct" in bundle["not_checked"]
    assert "loss_pct" not in bundle["checks"]["wan"]
    assert [f["id"] for f in bundle["findings"]] == ["POE-001"]
    assert main(["--site", "nope"]) == 1


def test_missing_metrics_are_not_ok() -> None:
    assert evaluate_drift({}, {"checks": {}})["status"] == "incomplete"


def test_redaction() -> None:
    out = redact_obj({"wifi_psk": "a1", "note": "password=b2 Bearer c3", "list": ["token: d4"]})
    assert not any(secret in json.dumps(out) for secret in ("a1", "b2", "c3", "d4"))


def test_install(tmp_path) -> None:
    assert _run("install.py", "--project", str(tmp_path)).returncode == 0
    assert (tmp_path / ".agents/skills/omada-controller/SKILL.md").is_file()
    assert _run("install.py", "--project", str(tmp_path)).returncode == 1
