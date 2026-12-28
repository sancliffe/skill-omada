"""Shared redaction for everything the scripts write."""

from __future__ import annotations

import re
from typing import Any

_KEYS = re.compile(r"(?i)password|passwd|secret|token|cookie|psk|authorization|api[_-]?key|private[_-]?key|^key$")
_INLINE = re.compile(r"(?i)\b(password|passwd|secret|token|psk|api[_-]?key)(\s*[:=]\s*)\S+")
_BEARER = re.compile(r"(?i)(bearer\s+)[A-Za-z0-9._~+/=-]+")


def redact_obj(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: "[REDACTED]" if _KEYS.search(str(k)) else redact_obj(v) for k, v in value.items()}
    if isinstance(value, list):
        return [redact_obj(v) for v in value]
    if isinstance(value, str):
        return _BEARER.sub(r"\1[REDACTED]", _INLINE.sub(r"\1\2[REDACTED]", value))
    return value
