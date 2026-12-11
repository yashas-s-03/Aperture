"""Byte-range requests for media playback.

Starlette's FileResponse parses Range headers (bytes=a-b, a-, -n), clamps to
the file size, streams in chunks, and answers 206/416 with Content-Range and
Accept-Ranges. media_response now delegates to it instead of buffering the
whole range in memory.
"""
from __future__ import annotations

from pathlib import Path

import pytest
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
from starlette.responses import FileResponse

from processing_indexing.debug_api import media_response


class _DummyRequest:
    """Minimal stand-in: media_response no longer reads the request itself;

    Starlette reads the Range header at send time. Kept only so the signature
    is satisfied when constructing the response directly."""

    def __init__(self) -> None:
        self.headers = {}


@pytest.fixture()
def media_file(tmp_path: Path) -> Path:
    path = tmp_path / "video.mp4"
    path.write_bytes(b"0123456789" * 10)  # 100 bytes
    return path


def test_media_response_returns_streaming_file_response(media_file: Path):
    response = media_response(media_file, _DummyRequest())
    assert isinstance(response, FileResponse)


@pytest.mark.parametrize(
    "range_header,expected_status,expected_content_range,expected_body",
    [
        # No range: 200, whole file.
        (None, 200, None, b"0123456789" * 10),
        # bytes=first-last.
        ("bytes=0-4", 206, "bytes 0-4/100", b"01234"),
        ("bytes=10-19", 206, "bytes 10-19/100", b"0123456789"),
        # bytes=start- : to end of file.
        ("bytes=95-", 206, "bytes 95-99/100", b"56789"),
        # bytes=-n : last n bytes (suffix range).
        ("bytes=-5", 206, "bytes 95-99/100", b"56789"),
        ("bytes=-100", 206, "bytes 0-99/100", b"0123456789" * 10),
        # Unsatisfiable: first byte beyond file size.
        ("bytes=100-200", 416, "bytes */100", b""),
        # Malformed: start greater than end (Starlette treats as 400).
        ("bytes=50-10", 400, None, b""),
    ],
)
def test_range_table(
    media_file: Path,
    range_header: str | None,
    expected_status: int,
    expected_content_range: str | None,
    expected_body: bytes,
):
    app = FastAPI()

    @app.get("/media")
    def _media(request: Request):
        return media_response(media_file, request)

    client = TestClient(app)
    headers = {"Range": range_header} if range_header else {}
    response = client.get("/media", headers=headers)

    assert response.status_code == expected_status
    if expected_status in (200, 206):
        assert response.content == expected_body
        assert response.headers["accept-ranges"] == "bytes"
    if expected_content_range is not None:
        assert response.headers["content-range"] == expected_content_range
