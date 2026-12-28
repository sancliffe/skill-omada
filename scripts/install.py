#!/usr/bin/env python3
"""Copy this skill to where Google Antigravity and Gemini CLI look for skills."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "omada-controller"
SKIP = shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache", ".venv", ".env", "omada.cfg",
                              "*.pem", "*.key", "*.crt", "*.jks", "*.pfx", "*.pcap", ".git")


def destinations(target: str, project: Path, home: Path) -> list[Path]:
    paths = {
        "workspace": [project / ".agents" / "skills"],
        "antigravity": [home / ".gemini" / "config" / "skills"],
        "gemini-cli": [home / ".gemini" / "skills"],
    }
    return [p / NAME for p in paths[target]]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", default="workspace", choices=("workspace", "antigravity", "gemini-cli"),
                        help="workspace (.agents/skills, read by both) or a global folder.")
    parser.add_argument("--project", type=Path, default=Path.cwd(), help="Project root for --target workspace.")
    parser.add_argument("--force", action="store_true", help="Replace an existing copy.")
    parser.add_argument("--dry-run", action="store_true", help="Show the destination only.")
    args = parser.parse_args(argv)
    for dest in destinations(args.target, args.project.resolve(), Path.home()):
        if dest == ROOT or ROOT in dest.parents or dest in ROOT.parents:
            print(f"Destination overlaps the source: {dest}", file=sys.stderr)
            return 2
        if args.dry_run:
            print(f"Would install to {dest}")
            continue
        if dest.exists():
            if not args.force:
                print(f"{dest} exists; use --force to replace it.", file=sys.stderr)
                return 1
            shutil.rmtree(dest)
        shutil.copytree(ROOT, dest, ignore=SKIP)
        print(f"Installed to {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
