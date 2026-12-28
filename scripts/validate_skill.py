#!/usr/bin/env python3
"""Offline validator for skill-omada structure, frontmatter, gitignore, and Python syntax."""

from __future__ import annotations

import ast
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REQUIRED_FILES = [
    "SKILL.md",
    "README.md",
    "CHANGELOG.md",
    ".gitignore",
    "scripts/check_env.py",
    "examples/list_devices.py",
    "examples/topology_summary.py",
]


def validate() -> list[str]:
    errors: list[str] = []
    for rel in REQUIRED_FILES:
        if not (ROOT / rel).is_file():
            errors.append(f"Missing required file: {rel}")

    skill_md = ROOT / "SKILL.md"
    if skill_md.is_file():
        text = skill_md.read_text(encoding="utf-8")
        if not text.startswith("---\n"):
            errors.append("SKILL.md missing YAML frontmatter opener")
        elif "\n---\n" not in text[4:]:
            errors.append("SKILL.md missing YAML frontmatter closer")

    gitignore = ROOT / ".gitignore"
    if gitignore.is_file():
        gi_text = gitignore.read_text(encoding="utf-8")
        if "```" in gi_text:
            errors.append(".gitignore contains Markdown fence wrappers")

    for py_path in sorted(ROOT.rglob("*.py")):
        try:
            ast.parse(py_path.read_text(encoding="utf-8"))
        except SyntaxError as exc:
            errors.append(f"Syntax error in {py_path.relative_to(ROOT)}: {exc}")

    return errors


def main() -> int:
    errors = validate()
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print(f"OK: validated {ROOT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
