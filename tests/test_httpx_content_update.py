from __future__ import annotations

import httpx
from httpx._content import encode_request
import pytest

from saic_ismart_client_ng.net.httpx import update_httpx_request_with_content


@pytest.mark.parametrize("content", [b"abc", "abc", b"", "", "é"])
def test_matches_httpx_encode_request(content: str | bytes) -> None:
    as_bytes = content if isinstance(content, bytes) else content.encode("utf-8")
    expected_headers, _ = encode_request(content=as_bytes)

    request = httpx.Request("GET", "https://example.com")
    update_httpx_request_with_content(request, content)

    assert request.content == as_bytes
    assert isinstance(request.stream, httpx.SyncByteStream)
    assert b"".join(request.stream) == as_bytes
    assert request.headers.get("Content-Length") == expected_headers.get(
        "Content-Length"
    )
