import sys

import aiograpi.httpx_ext  # noqa: F401  (must resolve its own JSON fallback before the alias below exists)
from aiograpi import compat_json

try:
    import orjson  # noqa: F401
except ImportError:
    sys.modules["orjson"] = compat_json
