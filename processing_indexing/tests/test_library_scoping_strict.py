"""Library scoping is strict: a missing ``X-Library-Id`` is rejected.

Per D5, absent/blank/malformed ids return 400 ``library_id_required`` unless
``ALLOW_SHARED_LIBRARY=true``. ``/clear`` only ever empties the caller's own
library.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime

from fastapi.testclient import TestClient

from processing_indexing import debug_api, drive_library
from processing_indexing.drive_library import IndexedWindow, library_for, tokenize
from processing_indexing.runtime_limits import allow_shared_library


def _window(video_id: str = "video-a") -> IndexedWindow:
    window = IndexedWindow(
        video_id=video_id,
        video_name="camera-01.mp4",
        window_id=f"{video_id}-w0",
        start=0.0,
        end=10.0,
        caption="A red car parks outside the gate",
        transcript="the red car arrives",
        objects=["car"],
        actions=["parking"],
        audio_events=[],
        search_terms=[],
        camera="CAM01",
        recorded_at=datetime(2026, 8, 6, 14, 30),
    )
    window.tokens = Counter(tokenize(window.searchable_text()))
    return window


def _add(window_lib, video_id: str = "video-a") -> None:
    window_lib.add({"id": video_id, "name": f"{video_id}.mp4"}, [_window(video_id)])


def _client() -> TestClient:
    return TestClient(debug_api.app)


def _reset_default() -> None:
    drive_library.LIBRARY.windows = []
    drive_library.LIBRARY.videos = {}


def test_missing_library_id_is_rejected_with_code():
    _reset_default()
    response = _client().get("/api/quick/library/videos")
    assert response.status_code == 400
    body = response.json()
    assert body["code"] == "library_id_required"
    assert "X-Library-Id" in body["detail"]


def test_blank_library_id_is_rejected_with_code():
    _reset_default()
    response = _client().get(
        "/api/quick/library/videos", headers={"X-Library-Id": "   "}
    )
    assert response.status_code == 400
    assert response.json()["code"] == "library_id_required"


def test_valid_library_id_is_accepted():
    _reset_default()
    _add(library_for("strict-browser"))
    response = _client().get(
        "/api/quick/library/videos", headers={"X-Library-Id": "strict-browser"}
    )
    assert response.status_code == 200
    assert response.json()["total_windows"] == 1


def test_clear_requires_library_id():
    _reset_default()
    response = _client().post("/api/quick/library/clear")
    assert response.status_code == 400
    assert response.json()["code"] == "library_id_required"


def test_clear_only_touches_the_calling_library():
    _reset_default()
    _add(library_for("strict-clear-a"))
    _add(library_for("strict-clear-b"), video_id="video-b")
    client = _client()
    client.post(
        "/api/quick/library/clear", headers={"X-Library-Id": "strict-clear-a"}
    )
    assert library_for("strict-clear-a").windows == []
    assert len(library_for("strict-clear-b").windows) == 1


def test_allow_shared_library_true_allows_missing_id(monkeypatch):
    _reset_default()
    monkeypatch.setenv("ALLOW_SHARED_LIBRARY", "true")
    assert allow_shared_library() is True
    response = _client().get("/api/quick/library/videos")
    # Falls back to the shared default library (empty).
    assert response.status_code == 200
    assert response.json()["total_windows"] == 0
