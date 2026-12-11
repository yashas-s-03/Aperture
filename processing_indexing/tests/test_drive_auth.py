"""Drive credentials travel in a header, never a URL.

The API key used to be appended as ``?key=...``. URLs leak: they appear in
exception messages, process listings, access logs, and any proxy in between.
Google accepts the key in ``X-Goog-Api-Key``, so the connector sends it there.
"""
import json
from urllib.request import Request

from fastapi.testclient import TestClient

from processing_indexing import debug_api, drive_connector, drive_library


class _Response:
    def __init__(self, payload: bytes) -> None:
        self._payload = payload
        self._sent = False

    def __enter__(self):
        return self

    def __exit__(self, *exc_info):
        return False

    def read(self, size: int | None = None) -> bytes:
        if self._sent:
            return b""
        self._sent = True
        return self._payload

    def close(self) -> None:
        pass


def _headers(request: Request) -> dict[str, str]:
    return {name.lower(): value for name, value in request.header_items()}


def test_listing_sends_the_key_as_a_header(monkeypatch):
    calls: list[Request] = []

    def fake_urlopen(request, timeout=60):
        calls.append(request)
        return _Response(json.dumps({"files": []}).encode())

    monkeypatch.setattr(drive_connector.urllib.request, "urlopen", fake_urlopen)

    drive_connector.list_drive_videos(folder="folder1234567890", api_key="SECRET")

    assert calls, "the listing request was not made"
    request = calls[0]
    assert _headers(request)["x-goog-api-key"] == "SECRET"
    assert "key=" not in request.full_url
    assert "SECRET" not in request.full_url


def test_download_sends_the_key_as_a_header(monkeypatch, tmp_path):
    calls: list[Request] = []

    def fake_urlopen(request, timeout=60):
        calls.append(request)
        return _Response(b"video-bytes")

    monkeypatch.setattr(drive_connector.urllib.request, "urlopen", fake_urlopen)
    destination = tmp_path / "video.mp4"

    drive_connector.fetch_drive_file("file-id", destination, "SECRET")

    assert destination.read_bytes() == b"video-bytes"
    request = calls[0]
    assert _headers(request)["x-goog-api-key"] == "SECRET"
    assert "key=" not in request.full_url
    assert "SECRET" not in request.full_url


def test_library_playback_sends_the_key_as_a_header(monkeypatch):
    monkeypatch.setenv("ALLOW_SERVER_API_KEY", "true")
    monkeypatch.setenv("GOOGLE_API_KEY", "SECRET")
    calls: list[Request] = []

    def fake_urlopen(request, timeout=60):
        calls.append(request)
        return _Response(b"playback")

    monkeypatch.setattr(
        drive_library.urllib.request, "urlopen", fake_urlopen
    )
    drive_library.library_for("browser-a").add(
        {"id": "video-a", "name": "a.mp4"}, []
    )
    client = TestClient(debug_api.app)

    response = client.get(
        "/api/quick/library/media/video-a",
        headers={"X-Library-Id": "browser-a"},
    )

    assert response.status_code == 200
    assert response.content == b"playback"
    request = calls[0]
    assert _headers(request)["x-goog-api-key"] == "SECRET"
    assert "key=" not in request.full_url
    assert "SECRET" not in request.full_url
