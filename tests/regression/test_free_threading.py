import subprocess
import sys

import httpx
import pytest

from aiograpi import compat_json
from aiograpi.extractors import extract_about_v1
from aiograpi.httpx_ext import ZstdDecoder

if sys.version_info >= (3, 14):
    from compression.zstd import compress
else:
    from zstandard import compress


def test_dumps_matches_orjson_text():
    assert compat_json.dumps({"a": [1, "2024년 3월"]}) == '{"a":[1,"2024년 3월"]}'.encode()


@pytest.mark.parametrize("body", [b"", b"\xff\xfe{}", b"<html>", b'{"a":1}\n{"b":2}', None])
def test_loads_reports_every_bad_body_as_json_error(body):
    with pytest.raises(compat_json.JSONDecodeError):
        compat_json.loads(body)


def test_about_keeps_non_ascii_date(monkeypatch):
    monkeypatch.setattr("aiograpi.extractors.orjson", compat_json)
    data = {"title": "Date joined", 'a")': "2024년 3월", "b": 1}
    assert extract_about_v1(data).date == "2024년 3월"


def test_zstd_decoder_streams_and_joins_frames():
    raw = bytes(range(256)) * 500
    body = compress(raw) + compress(raw)
    decoder = ZstdDecoder()
    out = b"".join(decoder.decode(body[i : i + 77]) for i in range(0, len(body), 77))
    assert out + decoder.flush() == raw * 2


def test_zstd_decoder_rejects_truncated_body():
    decoder = ZstdDecoder()
    decoder.decode(compress(b"hello" * 100)[:-3])
    with pytest.raises(httpx.DecodingError):
        decoder.flush()


def test_httpx_response_decodes_zstd_json():
    response = httpx.Response(200, headers={"Content-Encoding": "zstd"}, content=compress('{"이름":1}'.encode()))
    assert response.json() == {"이름": 1}


@pytest.mark.skipif(not hasattr(sys, "_is_gil_enabled") or sys._is_gil_enabled(), reason="needs a free-threaded build")
def test_import_keeps_the_gil_off():
    code = "import sys, aiograpi; sys.exit(sys._is_gil_enabled())"
    assert subprocess.run([sys.executable, "-c", code], check=False).returncode == 0
