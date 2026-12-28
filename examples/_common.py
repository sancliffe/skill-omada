#!/usr/bin/env python3
"""Shared CLI, environment, and connection helpers for the read-only examples."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from collections.abc import Awaitable, Callable
from typing import Any

try:
    from tplink_omada_client import OmadaClient, OmadaSiteClient
    from tplink_omada_client.exceptions import OmadaClientException
except ImportError:  # keep --help usable without the library
    OmadaClient = OmadaSiteClient = None
    OmadaClientException = None

# A collector returns the JSON payload and the lines of the text report.
Collector = Callable[[Any, Any], Awaitable[tuple[dict[str, Any], list[str]]]]


def env_bool(name: str, default: bool = True) -> bool:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def build_arg_parser(description: str) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--json", action="store_true", help="Output report as JSON.")
    parser.add_argument("--site", default=None, help="Override OMADA_SITE for this run.")
    return parser


async def _run(collect: Collector, site: str) -> tuple[dict[str, Any], list[str]]:
    async with OmadaClient(
        os.environ["OMADA_URL"].strip(),
        os.environ["OMADA_USERNAME"],
        os.environ["OMADA_PASSWORD"],
        verify_ssl=env_bool("OMADA_VERIFY_SSL"),
    ) as controller:
        return await collect(await controller.get_site_client(site), controller)


def run_audit(args: argparse.Namespace, collect: Collector) -> int:
    """Connect, run the collector, and print its report. Returns the exit code."""
    missing = [k for k in ("OMADA_URL", "OMADA_USERNAME", "OMADA_PASSWORD") if not os.environ.get(k)]
    if missing:
        print(f"Missing required environment variables: {', '.join(missing)}", file=sys.stderr)
        return 2
    if OmadaClient is None:
        print("tplink-omada-client is not installed (Python 3.13+ required).", file=sys.stderr)
        return 2

    site = (args.site or os.environ.get("OMADA_SITE") or "Default").strip() or "Default"
    try:
        payload, lines = asyncio.run(_run(collect, site))
    except OmadaClientException as err:
        print(f"Omada request failed: {type(err).__name__}: {err}", file=sys.stderr)
        return 1

    payload = {"site": site, **payload}
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"SITE: {site}")
        print("\n".join(lines))
    return 0

def safe_attr(obj: Any, *names: str, default: Any = None) -> Any:
    """Safely read an attribute or dict key from Omada SDK models or raw payloads."""
    for name in names:
        if isinstance(obj, dict) and name in obj:
            val = obj[name]
            if val is not None:
                return val
        elif hasattr(obj, name):
            val = getattr(obj, name)
            if val is not None:
                return val
    return default

def status_name(obj: Any, attr: str = "status_category", default: str = "UNKNOWN") -> str:
    """Safely extract an enum/status name from an Omada SDK object."""
    val = getattr(obj, attr, None)
    if val is None:
        return default
    return getattr(val, "name", str(val))

def safe_int(val: Any, default: int = 0) -> int:
    """Safely coerce a value to int without raising on None or non-numeric strings."""
    if val is None or isinstance(val, bool):
        return default
    try:
        return int(val)
    except (TypeError, ValueError):
        return default

def safe_float(val: Any, default: float = 0.0) -> float:
    """Safely coerce a value to float without raising on None or non-numeric strings."""
    if val is None or isinstance(val, bool):
        return default
    try:
        return float(val)
    except (TypeError, ValueError):
        return default

def safe_str(val: Any, default: str = "") -> str:
    """Safely convert a value to a stripped string, returning default when None."""
    if val is None:
        return default
    text = str(val).strip()
    return text if text else default

def clamp_pct(value: float, low: float = 0.0, high: float = 100.0) -> float:
    """Clamp a percentage value to [low, high] rounded to one decimal place."""
    return round(max(low, min(high, value)), 1)

def safe_bool(val: Any, default: bool = False) -> bool:
    """Safely coerce Omada flags/strings into a boolean."""
    if val is None:
        return default
    if isinstance(val, bool):
        return val
    if isinstance(val, (int, float)):
        return val != 0
    text = str(val).strip().lower()
    if text in {"1", "true", "yes", "on", "enabled", "up"}:
        return True
    if text in {"0", "false", "no", "off", "disabled", "down"}:
        return False
    return default

def safe_list(val: Any) -> list[Any]:
    """Normalize Omada collection responses (list, tuple, set, or None) into a list."""
    if val is None:
        return []
    if isinstance(val, list):
        return val
    if isinstance(val, (tuple, set)):
        return list(val)
    return [val]

def safe_dict(val: Any) -> dict[str, Any]:
    """Safely return a dictionary from an Omada raw_data/payload attribute."""
    return val if isinstance(val, dict) else {}

import re as _re

_SECRET_PATTERNS = (
    _re.compile(r"(?i)(password|passwd|token|secret|psk|api[_-]?key|authorization)\s*[:=]\s*\S+"),
    _re.compile(r"(?i)bearer\s+[a-z0-9._-]+"),
)

def redact_text(text: str) -> str:
    """Redact passwords, tokens, PSKs, and bearer strings from output."""
    out = text
    for pat in _SECRET_PATTERNS:
        out = pat.sub(lambda m: f"{m.group(0).split('=')[0].split(':')[0]}=[REDACTED]", out)
    return out


def emit_json(value: Any) -> None:
    print(json.dumps(value, indent=2))
