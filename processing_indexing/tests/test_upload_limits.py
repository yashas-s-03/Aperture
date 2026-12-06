"""Upload and video-duration caps.

An operator must be able to bound one request's disk, memory, and provider
spend without a code change. The defaults are documented in DEPLOY.md.
"""
from io import BytesIO

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from processing_indexing import quick_demo
from processing_indexing import debug_api
from processing_indexing.debug_jobs import JobManager
from processing_indexing.upload_guard import UploadTooLargeError, copy_upload_limited


def test_copy_upload_limited_rejects_a_stream_over_the_cap():
    payload = BytesIO(b"x" * 32)
    with pytest.raises(UploadTooLargeError):
        copy_upload_limited(payload, BytesIO(), limit_bytes=16)


def test_copy_upload_limited_allows_a_stream_at_the_cap():
    payload = BytesIO(b"x" * 16)
    destination = BytesIO()
    assert copy_upload_limited(payload, destination, limit_bytes=16) == 16
    assert destination.getvalue() == b"x" * 16


@pytest.fixture()
def search_client(tmp_path, monkeypatch):
    monkeypatch.setattr(quick_demo, "_CLIP_ROOT", tmp_path / "clips")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("ALLOW_SERVER_API_KEY", "true")
    app = FastAPI()
    app.include_router(quick_demo.router)
    return TestClient(app)


def test_search_rejects_an_upload_over_max_upload_mb(
    search_client: TestClient, monkeypatch
):
    monkeypatch.setenv("MAX_UPLOAD_MB", "1")

    response = search_client.post(
        "/api/quick/search",
        files={"video": ("clip.mp4", b"x" * (2 * 1024 * 1024), "video/mp4")},
        data={"query": "red car"},
    )

    assert response.status_code == 413
    assert "1 MB" in response.json()["detail"]


def test_search_rejects_a_video_over_max_video_minutes(
    search_client: TestClient, monkeypatch
):
    monkeypatch.setenv("MAX_VIDEO_MINUTES", "2")
    monkeypatch.setattr(quick_demo, "_probe_duration", lambda _path: 600.0)

    response = search_client.post(
        "/api/quick/search",
        files={"video": ("clip.mp4", b"not-a-real-video", "video/mp4")},
        data={"query": "red car"},
    )

    assert response.status_code == 413
    assert "2 minute" in response.json()["detail"]


def test_processing_upload_rejects_an_oversized_body(monkeypatch, tmp_path):
    monkeypatch.setenv("MAX_UPLOAD_MB", "1")
    monkeypatch.setattr(debug_api, "manager", JobManager(tmp_path))
    client = TestClient(debug_api.app)

    response = client.post(
        "/api/processing/jobs",
        files={"video": ("clip.mp4", b"x" * (2 * 1024 * 1024), "video/mp4")},
        data={"configuration": "{}"},
    )

    assert response.status_code == 413
