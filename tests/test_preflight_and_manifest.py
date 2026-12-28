import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from bundle_manifest import build_manifest  # noqa: E402
from preflight_check import run_preflight  # noqa: E402


class TestPreflightAndManifest(unittest.TestCase):
    def test_preflight_rejects_http_endpoint(self):
        res = run_preflight({"OMADA_CONTROLLER_URL": "http://omada.local:8043"})
        self.assertEqual(res["status"], "fail")

    def test_manifest_validates_schema_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text(json.dumps({"hello": "world"}), encoding="utf-8")
            manifest = build_manifest(Path(tmp))
            self.assertFalse(manifest["valid"])
            self.assertEqual(manifest["file_count"], 1)


if __name__ == "__main__":
    unittest.main()
