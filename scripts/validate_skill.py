#!/usr/bin/env python3
"""Offline checks: required files, SKILL.md frontmatter, .gitignore, referenced scripts, Python syntax."""

from __future__ import annotations

import ast
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REQUIRED = ("SKILL.md", "README.md", "CHANGELOG.md", "LICENSE", ".gitignore", "examples/_common.py")


def check(root: pathlib.Path = ROOT) -> list[str]:
    errors = [f"missing {name}" for name in REQUIRED if not (root / name).is_file()]

    skill = root / "SKILL.md"
    if skill.is_file():
        match = re.match(r"---\n(.*?)\n---\n", skill.read_text(encoding="utf-8"), re.DOTALL)
        if not match:
            errors.append("SKILL.md has no YAML frontmatter")
        else:
            for key in ("name", "description"):
                if not re.search(rf"^{key}:\s*\S", match.group(1), re.MULTILINE):
                    errors.append(f"SKILL.md frontmatter lacks {key}")

    gitignore = root / ".gitignore"
    if gitignore.is_file() and "```" in gitignore.read_text(encoding="utf-8"):
        errors.append(".gitignore contains Markdown fence wrappers")

    for doc in ("SKILL.md", "README.md"):
        path = root / doc
        if path.is_file():
            for name in set(re.findall(r"\b([a-z_]+_(?:audit|check|summary|report|devices|diagnostics|helper|triage|timeline|guardrails|diff)\.py)", path.read_text(encoding="utf-8"))):
                if not any((root / d / name).is_file() for d in ("examples", "scripts")):
                    errors.append(f"{doc} refers to missing script {name}")

    for path in [root / "SKILL.md", root / "README.md", *sorted((root / "references").glob("*.md"))]:
        if path.is_file():
            for name in set(re.findall(r"\b((?:scripts|examples|references)/[A-Za-z0-9_-]+\.(?:py|md))", path.read_text(encoding="utf-8"))):
                if not (root / name).is_file():
                    errors.append(f"{path.name} refers to missing file {name}")

    for path in sorted(root.rglob("*.py")):
        if ".venv" in path.parts:
            continue
        try:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError as err:
            errors.append(f"{path.relative_to(root)}: {err}")
    return errors


def main() -> int:
    errors = check()
    for error in errors:
        print(f"ERROR: {error}")
    if not errors:
        print("Skill bundle OK")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
