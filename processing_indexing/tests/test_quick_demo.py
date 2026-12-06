"""Chunked-search failure semantics.

A long video is scanned in independent chunks. If every chunk fails the user
must see an error, not a confident "no matches" summary; if only some fail the
summary and diagnostics must say so instead of silently under-reporting.
"""
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from processing_indexing import quick_demo
from processing_indexing.chunking import Chunk
from processing_indexing.gemini_runtime import GeminiRuntimeError


class _FakeDiagnostics:
    def as_dict(self) -> dict:
        return {"model": "fake", "operation": "quick_search_chunk", "attempts": []}


def _fake_runtime(fail_names: set[str]):
    class FakeRuntime:
        def __init__(self, api_key: str):
            self.api_key = api_key

        def generate_json(self, *, media_path, **_kwargs):
            if Path(media_path).name in fail_names:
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

    return FakeRuntime


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(quick_demo, "_CLIP_ROOT", tmp_path / "clips")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("ALLOW_SERVER_API_KEY", "true")
    monkeypatch.setattr(quick_demo, "_probe_duration", lambda _path: 400.0)
    monkeypatch.setattr(quick_demo, "_cut_clip", lambda *_args, **_kwargs: False)
    chunks = [
        Chunk(path=tmp_path / "chunk_000.mp4", offset_seconds=0.0, duration_seconds=120.0),
        Chunk(path=tmp_path / "chunk_001.mp4", offset_seconds=115.0, duration_seconds=120.0),
    ]
    monkeypatch.setattr(quick_demo, "split_into_chunks", lambda *_args, **_kwargs: chunks)
    app = FastAPI()
    app.include_router(quick_demo.router)
    return TestClient(app)


def _search(client: TestClient):
    return client.post(
        "/api/quick/search",
        files={"video": ("clip.mp4", b"not-a-real-video", "video/mp4")},
        data={"query": "red car", "model": "gemini-3.1-flash-lite"},
    )


def test_all_chunks_failing_is_a_provider_error_not_no_matches(client, monkeypatch):
    monkeypatch.setattr(
        quick_demo,
        "GoogleGenAIRuntime",
        _fake_runtime({"chunk_000.mp4", "chunk_001.mp4"}),
    )

    response = _search(client)

    assert response.status_code == 502
    assert "could not" in response.json()["detail"].lower()


def test_partial_chunk_failure_is_reported_truthfully(client, monkeypatch):
    monkeypatch.setattr(
        quick_demo, "GoogleGenAIRuntime", _fake_runtime({"chunk_001.mp4"})
    )

    response = _search(client)

    assert response.status_code == 200
    body = response.json()
    assert body["diagnostics"]["chunks_failed"] == 1
    assert body["diagnostics"]["chunks"] == 2
    assert "1 of 2" in body["summary"]
    assert body["moments"]


def test_all_chunks_succeed_reports_zero_failures(client, monkeypatch):
    monkeypatch.setattr(quick_demo, "GoogleGenAIRuntime", _fake_runtime(set()))

    response = _search(client)

    assert response.status_code == 200
    body = response.json()
    assert body["diagnostics"]["chunks_failed"] == 0
    assert "could not" not in body["summary"].lower()
