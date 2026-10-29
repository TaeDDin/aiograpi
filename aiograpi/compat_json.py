"""Fallback JSON module when orjson is not installed (e.g. Free-threaded Python)."""

from __future__ import annotations

import json
from json import JSONDecodeError

__all__ = ["dumps", "loads", "JSONDecodeError"]


def loads(s: str | bytes | bytearray, *args, **kwargs):
    if isinstance(s, (bytes, bytearray)):
        s = s.decode("utf-8")
    return json.loads(s, *args, **kwargs)


def dumps(obj, *args, **kwargs) -> bytes:
    if "default" not in kwargs:
        kwargs["default"] = str
    return json.dumps(obj, *args, **kwargs).encode("utf-8")
