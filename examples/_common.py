#!/usr/bin/env python3
"""Shared CLI, environment, and Omada client helpers for read-only examples."""

from __future__ import annotations

import argparse
import os
import sys
from typing import Any

from tplink_omada_client import OmadaSiteClient


def env_bool(name: str, default: bool = True) -> bool:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def build_arg_parser(description: str, *, extra_flags: list[tuple[str, dict[str, Any]]] | None = None) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--json", action="store_true", help="Output report as JSON.")
    parser.add_argument("--site", default=None, help="Override OMADA_SITE for this run.")
    if extra_flags:
        for flag, kwargs in extra_flags:
            parser.add_argument(flag, **kwargs)
    return parser


def create_site_client(site_override: str | None = None) -> tuple[str, OmadaSiteClient] | None:
    missing = [k for k in ("OMADA_URL", "OMADA_USERNAME", "OMADA_PASSWORD") if not os.environ.get(k)]
    if missing:
        print(f"Missing required environment variables: {', '.join(missing)}", file=sys.stderr)
        return None

    url = os.environ["OMADA_URL"].strip()
    username = os.environ["OMADA_USERNAME"]
    password = os.environ["OMADA_PASSWORD"]
    site = (site_override or os.environ.get("OMADA_SITE") or "Default").strip() or "Default"
    verify_ssl = env_bool("OMADA_VERIFY_SSL", default=True)

    client = OmadaSiteClient(
        url=url,
        username=username,
        password=password,
        site=site,
        verify_ssl=verify_ssl,
    )
    return site, client


def safe_attr(obj: Any, *names: str, default: Any = None) -> Any:
    for name in names:
        val = getattr(obj, name, None)
        if val is not None:
            return val
    return default
