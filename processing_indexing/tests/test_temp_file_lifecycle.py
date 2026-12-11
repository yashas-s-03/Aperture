"""Temp-file lifecycle in the quick paths.

Workspaces must be removed on failure and reduced to only clip_*.mp4 on
success. Clip expiry is handled by a background sweeper, not per-request.
"""
from __future__ import annotations

import threading
import time
import os
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from processing_indexing import quick_demo
from processing_indexing.chunking import Chunk
from processing_indexing.gemini_runtime import GeminiRuntimeError


class _FakeDiagnostics:
    def as_dict(self) -> dict:
        return {"model": "fake", "operation": "quick_search"}


class _FakeRuntime:
    def __init__(self, api_key: str, fail: bool = False):
        self.api_key = api_key
        self.fail = fail

    def generate_json(self, *, media_path, **_kwargs):
        if self.fail:
            raise GeminiRuntimeError("provider exploded")
        return (
            {
                "summary": "one moment",
                "moments": [
                    {
                        "start_seconds": 1.0,
                        "end_seconds": 3.0,
                        "description": "a thing happens",
                        "confidence": 0.9,
                    }
                ],
            },
            _FakeDiagnostics(),
        )


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(quick_demo, "CLIP_ROOT", tmp_path / "clips")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("ALLOW_SERVER_API_KEY", "true")
    monkeypatch.setattr(quick_demo, "probe_duration", lambda _path: 400.0)
    monkeypatch.setattr(quick_demo, "check_video_duration", lambda _d: None)
    monkeypatch.setattr(quick_demo, "save_upload", lambda _u, dest: Path(dest).write_bytes(b"\x00\x00"))
    chunks = [
        Chunk(path=tmp_path / "chunk_000.mp4", offset_seconds=0.0, duration_seconds=120.0),
        Chunk(path=tmp_path / "chunk_001.mp4", offset_seconds=115.0, duration_seconds=120.0),
    ]
    monkeypatch.setattr(quick_demo, "split_into_chunks", lambda *_a, **_k: chunks)
    monkeypatch.setattr(
        quick_demo,
        "_coerce_moments",
        lambda _p, _d: [{"start": 1.0, "end": 3.0, "description": "x", "confidence": 0.9}],
    )
    app = FastAPI()
    app.include_router(quick_demo.router)
    return TestClient(app)


def _cut_clip_makes_file(source, start, end, destination):
    destination.write_bytes(b"clip")
    return True


def test_failed_search_leaves_no_workspace(client, monkeypatch, tmp_path):
    monkeypatch.setattr(quick_demo, "GoogleGenAIRuntime", lambda api_key: _FakeRuntime(api_key, fail=True))
    response = client.post(
        "/api/quick/search",
        files={"video": ("clip.mp4", b"\x00\x00", "video/mp4")},
        data={"query": "red car", "model": "gemini-3.1-flash-lite"},
    )
    assert response.status_code == 502
    # Whatever request_id the failed run used, no workspace dir remains.
    assert not any(p.is_dir() for p in (tmp_path / "clips").iterdir()) if (tmp_path / "clips").exists() else True


def test_successful_search_keeps_only_clips(client, monkeypatch, tmp_path):
    monkeypatch.setattr(quick_demo, "GoogleGenAIRuntime", lambda api_key: _FakeRuntime(api_key, fail=False))
    monkeypatch.setattr(quick_demo, "_cut_clip", _cut_clip_makes_file)
    response = client.post(
        "/api/quick/search",
        files={"video": ("clip.mp4", b"\x00\x00", "video/mp4")},
        data={"query": "red car", "model": "gemini-3.1-flash-lite"},
    )
    assert response.status_code == 200
    body = response.json()
    request_id = body["request_id"]
    workspace = tmp_path / "clips" / request_id
    assert workspace.is_dir()
    entries = [e.name for e in workspace.iterdir()]
    # Only the clip file(s) survive; source and chunks are removed.
    assert all(name.startswith("clip_") and name.endswith(".mp4") for name in entries)
    assert any(name.startswith("clip_") for name in entries)


def test_sweeper_deletes_only_expired_dirs_and_skips_symlinks(tmp_path, monkeypatch):
    from processing_indexing.quick_demo import sweep_expired_clips

    monkeypatch.setattr(quick_demo, "CLIP_ROOT", tmp_path / "clips")
    monkeypatch.setenv("CLIP_TTL_MINUTES", "60")
    clip_root = tmp_path / "clips"
    clip_root.mkdir()

    expired = clip_root / "expired-dir"
    expired.mkdir()
    (expired / "file").write_text("x")
    old = time.time() - 70 * 60
    os.utime(expired, (old, old))

    recent = clip_root / "recent-dir"
    recent.mkdir()
    (recent / "file").write_text("x")

    link = clip_root / "symlink-dir"
    link.symlink_to(expired)

    removed = sweep_expired_clips()

    assert not expired.exists()
    assert recent.exists()
    assert link.is_symlink()  # symlink itself skipped (target already removed)
    assert removed == 1


def test_sweeper_stops_on_shutdown_event(tmp_path, monkeypatch):
    from processing_indexing.debug_api import _sweeper_loop

    monkeypatch.setattr(quick_demo, "CLIP_ROOT", tmp_path / "clips")
    monkeypatch.setenv("CLIP_TTL_MINUTES", "60")
    (tmp_path / "clips").mkdir()

    stop = threading.Event()
    calls = []
    import processing_indexing.debug_api as debug_api

    monkeypatch.setattr(debug_api, "sweep_expired_clips", lambda: (calls.append(1), 0)[1])

    thread = threading.Thread(target=_sweeper_loop, args=(stop,), daemon=True)
    thread.start()
    time.sleep(0.2)
    stop.set()
    thread.join(timeout=5)

    assert not thread.is_alive()
    assert len(calls) >= 1
