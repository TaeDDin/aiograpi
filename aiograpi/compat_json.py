"""Stand-in for orjson where it cannot be installed: it refuses to build for free-threaded Python."""

from __future__ import annotations

import json
from json import JSONDecodeError

__all__ = ["dumps", "loads", "JSONDecodeError"]


def loads(s: str | bytes | bytearray | memoryview):
    if isinstance(s, (bytes, bytearray, memoryview)):
        s = bytes(s)
        try:
            s = s.decode("utf-8")
        except UnicodeDecodeError as e:
            raise JSONDecodeError(f"invalid UTF-8: {e.reason}", s.decode("utf-8", "replace"), 0) from e
    elif not isinstance(s, str):
        raise JSONDecodeError("Input must be bytes, bytearray, memoryview, or str", "", 0)
    return json.loads(s)


def dumps(obj, default=str) -> bytes:
    # Callers search the serialized text, so it must be compact and unescaped like orjson's.
    return json.dumps(obj, default=default, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
