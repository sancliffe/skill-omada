"""Lightweight smoke checks for skill-omada example scripts."""

from __future__ import annotations

import ast
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXAMPLES_DIR = ROOT / "examples"


def test_all_examples_compile() -> None:
    py_files = sorted(EXAMPLES_DIR.glob("*.py"))
    assert py_files, "No example scripts found"
    for path in py_files:
        ast.parse(path.read_text(encoding="utf-8"))


def test_help_flags() -> None:
    for path in sorted(EXAMPLES_DIR.glob("*.py")):
        if path.name == "_common.py":
            continue
        res = subprocess.run(
            [sys.executable, str(path), "--help"],
            capture_output=True,
            text=True,
            check=False,
        )
        assert res.returncode == 0, f"{path.name} --help failed: {res.stderr}"
        assert "--json" in res.stdout
        assert "--site" in res.stdout
