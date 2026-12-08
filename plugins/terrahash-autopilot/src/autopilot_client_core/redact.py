"""Remove bearer tokens and JWTs from text before it can be printed or logged."""

from __future__ import annotations

import re

_BEARER = re.compile(r"Bearer\s+\S+", re.IGNORECASE)
_JWT = re.compile(r"eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]+")


def redact(text: str) -> str:
    """Replace credentials with a fixed placeholder."""
    cleaned = _BEARER.sub("Bearer [redacted]", text)
    return _JWT.sub("[redacted]", cleaned)
