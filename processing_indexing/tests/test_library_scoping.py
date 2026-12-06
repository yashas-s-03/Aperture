"""The Drive library is partitioned per browser, not shared by every visitor.

One process serves every demo visitor. Before this change a single in-memory
``LIBRARY`` meant one visitor could search, watch, or clear the videos another
visitor had indexed. The browser now generates a random library id and sends it
as ``X-Library-Id``; the backend keeps one index per id.
"""
from datetime import datetime
from collections import Counter

from fastapi.testclient import TestClient

from processing_indexing import debug_api, drive_library
from processing_indexing.drive_library import (
    IndexedWindow,
    library_for,
    normalize_library_id,
    tokenize,
)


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


def test_blank_or_missing_ids_share_the_default_library():
    assert normalize_library_id(None) == "default"
    assert normalize_library_id("   ") == "default"
    assert library_for(None) is library_for("")
    assert library_for("   ") is drive_library.LIBRARY


def test_each_id_gets_its_own_index():
    assert library_for("browser-a") is not library_for("browser-b")
    assert library_for("browser-a") is library_for("browser-a")


def test_adding_to_one_library_does_not_leak_into_another():
    library_for("browser-a").add({"id": "video-a", "name": "a.mp4"}, [_window("video-a")])

    assert len(library_for("browser-a").windows) == 1
    assert library_for("browser-b").windows == []
    assert library_for(None).windows == []


def test_videos_endpoint_is_scoped_by_the_header():
    library_for("browser-a").add({"id": "video-a", "name": "a.mp4"}, [_window("video-a")])
    client = TestClient(debug_api.app)

    scoped = client.get(
        "/api/quick/library/videos", headers={"X-Library-Id": "browser-a"}
    ).json()
    other = client.get(
        "/api/quick/library/videos", headers={"X-Library-Id": "browser-b"}
    ).json()
    # A missing X-Library-Id is rejected unless ALLOW_SHARED_LIBRARY is on.
    anonymous = client.get("/api/quick/library/videos")
    assert anonymous.status_code == 400
    assert anonymous.json()["code"] == "library_id_required"

    assert scoped["total_windows"] == 1
    assert [video["id"] for video in scoped["videos"]] == ["video-a"]
    assert other["videos"] == [] and other["total_windows"] == 0


def test_clear_only_empties_the_calling_library():
    library_for("browser-a").add({"id": "video-a", "name": "a.mp4"}, [_window("video-a")])
    library_for("browser-b").add({"id": "video-b", "name": "b.mp4"}, [_window("video-b")])
    client = TestClient(debug_api.app)

    client.post("/api/quick/library/clear", headers={"X-Library-Id": "browser-a"})

    assert library_for("browser-a").windows == []
    assert len(library_for("browser-b").windows) == 1


def test_search_media_url_carries_the_library_id():
    library_for("browser-a").add({"id": "video-a", "name": "a.mp4"}, [_window("video-a")])
    client = TestClient(debug_api.app)

    payload = client.post(
        "/api/quick/library/search",
        data={"query": "red car"},
        headers={"X-Library-Id": "browser-a"},
    ).json()

    assert payload["results"], "the seeded window should match"
    assert payload["results"][0]["media_url"].endswith("?library=browser-a")


def test_media_rejects_a_video_outside_the_calling_library():
    library_for("browser-a").add({"id": "video-a", "name": "a.mp4"}, [_window("video-a")])
    client = TestClient(debug_api.app)

    response = client.get(
        "/api/quick/library/media/video-a", params={"library": "browser-b"}
    )

    assert response.status_code == 404
