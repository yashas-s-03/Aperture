"""Library listing: pagination and payload-index caching.

`list_windows` used a single scroll call capped at 500 and asked for the full
payload every time, so collections with more than 500 windows silently
truncated and `ensure_window_payload_indexes` re-ran on every read. Listing now
pages through scroll offsets, requests only the fields the output needs, and
creates each collection's payload indexes once per process.
"""
from __future__ import annotations

from processing_indexing import library
from processing_indexing.profile_qdrant_store import (
    reset_payload_index_cache_for_tests,
)


class _Record:
    def __init__(self, pid, payload, vector=None):
        self.id = pid
        self.payload = payload
        self.vector = vector


class _ScrollClient:
    def __init__(self, windows):
        # windows: list of dict payloads keyed in insertion order.
        self.windows = [_Record(str(i), dict(w)) for i, w in enumerate(windows)]
        self.indexes = set()
        self.create_payload_index_calls = 0
        self.scroll_calls = 0

    def collection_exists(self, _collection_name):
        return True

    def create_payload_index(self, *, field_name, **_kwargs):
        self.create_payload_index_calls += 1
        self.indexes.add(field_name)

    def scroll(
        self,
        collection_name,
        scroll_filter=None,
        offset=None,
        limit=256,
        with_payload=True,
        with_vectors=False,
    ):
        self.scroll_calls += 1
        # Qdrant scroll: `offset` is the last point id; we page by position.
        start = 0 if offset is None else int(offset) + 1
        batch = self.windows[start : start + limit]
        next_offset = None
        if batch:
            next_offset = str(start + len(batch) - 1)
        return batch, next_offset

    def close(self):
        pass


def _windows(count: int, prefix: str = "w"):
    return [
        {
            "video_id": f"video-{i % 3}",
            "window_id": f"{prefix}-{i:05d}",
            "start": float(i * 10),
            "end": float(i * 10 + 5),
            "caption": f"caption {i}",
            "source_path": f"/tmp/video-{i % 3}.mp4",
        }
        for i in range(count)
    ]


def _install_client(monkeypatch, client):
    monkeypatch.setattr(library, "_client", lambda _settings: client)


def test_all_windows_listed_beyond_500(monkeypatch, tmp_path):
    reset_payload_index_cache_for_tests()
    client = _ScrollClient(_windows(600))
    _install_client(monkeypatch, client)
    monkeypatch.setenv("PROCESSING_JOBS_DIR", str(tmp_path))

    result = library.list_windows(settings=library.Settings(), limit=10000)

    assert result["truncated"] is False
    ids = {row["payload"]["window_id"] for row in result["windows"]}
    assert len(ids) == 600, f"expected 600 windows, got {len(ids)}"
    # Scroll must have paged (multiple scroll calls), not one capped call.
    assert client.scroll_calls > 1


def test_payload_index_created_once_per_process(monkeypatch, tmp_path):
    reset_payload_index_cache_for_tests()
    client = _ScrollClient(_windows(10))
    _install_client(monkeypatch, client)
    monkeypatch.setenv("PROCESSING_JOBS_DIR", str(tmp_path))

    settings = library.Settings()
    library.list_windows(settings=settings)
    library.list_windows(settings=settings, video_id="video-0")
    library.get_window(settings=settings, window_id="w-00000") if hasattr(
        library, "get_window"
    ) else None

    # create_payload_index runs once per field, not once per read.
    assert client.create_payload_index_calls == 2, client.create_payload_index_calls
    assert {"video_id", "window_id"}.issubset(client.indexes)


def test_truncated_when_exceeding_hard_cap(monkeypatch, tmp_path):
    reset_payload_index_cache_for_tests()
    client = _ScrollClient(_windows(250))
    _install_client(monkeypatch, client)
    monkeypatch.setenv("PROCESSING_JOBS_DIR", str(tmp_path))

    result = library.list_windows(settings=library.Settings(), limit=100)

    assert len(result["windows"]) == 100
    assert result["truncated"] is True


def test_requested_payload_fields_only(monkeypatch, tmp_path):
    reset_payload_index_cache_for_tests()
    seen_fields = []

    class FieldTrackingClient(_ScrollClient):
        def scroll(self, **kwargs):
            seen_fields.append(kwargs.get("with_payload"))
            return super().scroll(**kwargs)

    client = FieldTrackingClient(_windows(5))
    _install_client(monkeypatch, client)
    monkeypatch.setenv("PROCESSING_JOBS_DIR", str(tmp_path))

    library.list_windows(settings=library.Settings(), limit=10)

    # A field list (not True) should be passed once pagination is in place.
    assert any(isinstance(fields, (list, tuple)) for fields in seen_fields), seen_fields
