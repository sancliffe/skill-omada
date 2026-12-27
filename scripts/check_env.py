#!/usr/bin/env python3
"""Environment check for tplink-omada-client and omada CLI."""

from __future__ import annotations

import importlib.metadata
import os
import shutil
import sys

REQUIRED_ENV_VARS = ("OMADA_URL", "OMADA_USERNAME", "OMADA_PASSWORD")
OPTIONAL_ENV_VARS = ("OMADA_SITE", "OMADA_VERIFY_SSL", "XDG_CONFIG_HOME")


def main() -> int:
    failures = 0

    py_ver = sys.version_info
    py_ok = (py_ver.major, py_ver.minor) >= (3, 13)
    print(f"Python: {sys.version.split()[0]} ({'OK' if py_ok else 'WARN: 3.13+ recommended for v1.5+'})")

    for pkg in ("tplink-omada-client", "omada-client"):
        try:
            ver = importlib.metadata.version(pkg)
            if pkg == "omada-client":
                print(f"Package {pkg}: {ver} (WARN: unrelated package on PyPI)")
                failures += 1
            else:
                print(f"Package {pkg}: {ver} (OK)")
        except importlib.metadata.PackageNotFoundError:
            if pkg == "tplink-omada-client":
                print(f"Package {pkg}: NOT INSTALLED (ERROR)")
                failures += 1
            else:
                print(f"Package {pkg}: not installed (OK)")

    omada_bin = shutil.which("omada")
    print(f"CLI omada: {omada_bin or 'NOT FOUND'}")

    for var in REQUIRED_ENV_VARS:
        status = "set" if os.environ.get(var) else "MISSING"
        print(f"Env {var}: {status}")
        if status == "MISSING":
            failures += 1

    for var in OPTIONAL_ENV_VARS:
        val = os.environ.get(var)
        print(f"Env {var}: {val if val else '(default)'}")

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
