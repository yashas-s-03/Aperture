"""Stable provider error codes and secret-free messages.

Round 4 B2 replaces raw provider text in API responses with four stable codes
and curated, actionable sentences.  These tests exercise the Gemini and OpenAI
runtimes through the real search, index and Drive routes, and prove that a
key-shaped provider message never reaches the response body or the log.
"""

from __future__ import annotations

import logging

import pytest
from fastapi.testclient import TestClient

from processing_indexing import debug_api, drive_library, quick_demo, quick_index
from processing_indexing.gemini_runtime import (
    GeminiAuthenticationError,
    GeminiQuotaError,
    GeminiRuntimeError,
    GeminiTransportError,
)
from processing_indexing.openai_runtime import OpenAIRuntimeError
from processing_indexing.provider_errors import (
    PROVIDER_AUTH_FAILED,
    PROVIDER_ERROR,
    PROVIDER_QUOTA_EXCEEDED,
    PROVIDER_UNAVAILABLE,
    ProviderError,
)


class _Diagnostics:
    def as_dict(self) -> dict:
        return {"model": "fake", "operation": "test", "attempts": []}


def _gemini_runtime_raising(error: BaseException):
    class FakeRuntime:
        def __init__(self, api_key: str):
            self.api_key = api_key

        def generate_json(self, **_kwargs):
            raise error

    return FakeRuntime


def _openai_raising(error: BaseException):
    def fake(*_args, **_kwargs):
        raise error

    return fake


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("ALLOW_SERVER_API_KEY", "true")
    monkeypatch.setattr(quick_demo, "CLIP_ROOT", tmp_path / "clips")
    monkeypatch.setattr(quick_index, "CLIP_ROOT", tmp_path / "clips")
    monkeypatch.setattr(drive_library, "CLIP_ROOT", tmp_path / "clips")
    monkeypatch.setattr(quick_demo, "probe_duration", lambda _path: 10.0)
    monkeypatch.setattr(quick_demo, "should_chunk", lambda _duration: False)
    monkeypatch.setattr(quick_demo, "_cut_clip", lambda *_a, **_k: False)
    monkeypatch.setattr(quick_index, "probe_duration", lambda _path: 10.0)
    return TestClient(debug_api.app, raise_server_exceptions=False)


def _search(client: TestClient, model: str = "gemini-3.1-flash-lite"):
    return client.post(
        "/api/quick/search",
        files={"video": ("clip.mp4", b"not-a-real-video", "video/mp4")},
        data={"query": "red car", "model": model},
    )


def _index(client: TestClient, model: str = "gemini-3.1-flash-lite"):
    return client.post(
        "/api/quick/index",
        files={"video": ("clip.mp4", b"not-a-real-video", "video/mp4")},
        data={"model": model},
    )


GEMINI_CASES = [
    (GeminiAuthenticationError("provider said no"), "provider_auth_failed"),
    (GeminiQuotaError("provider said slow down"), "provider_quota_exceeded"),
    (GeminiTransportError("provider said timeout"), "provider_unavailable"),
    (GeminiRuntimeError("provider said something odd"), "provider_error"),
]


@pytest.mark.parametrize("error,expected", GEMINI_CASES)
def test_quick_search_maps_gemini_failures_to_stable_codes(
    client, monkeypatch, error, expected
):
    monkeypatch.setattr(
        quick_demo, "GoogleGenAIRuntime", _gemini_runtime_raising(error)
    )

    response = _search(client)

    assert response.status_code == 502
    body = response.json()
    assert body["code"] == expected
    assert body["detail"]
    assert "request_id" in body


@pytest.mark.parametrize("error,expected", GEMINI_CASES)
def test_quick_index_maps_gemini_failures_to_stable_codes(
    client, monkeypatch, error, expected
):
    monkeypatch.setattr(
        quick_index, "GoogleGenAIRuntime", _gemini_runtime_raising(error)
    )

    response = _index(client)

    assert response.status_code == 502
    body = response.json()
    assert body["code"] == expected
    assert body["detail"]
    assert "request_id" in body


OPENAI_CASES = [
    (OpenAIRuntimeError("bad key", status=401), "provider_auth_failed"),
    (OpenAIRuntimeError("quota", status=429), "provider_quota_exceeded"),
    (OpenAIRuntimeError("server", status=503), "provider_unavailable"),
    (OpenAIRuntimeError("could not reach", unavailable=True), "provider_unavailable"),
    (OpenAIRuntimeError("odd payload"), "provider_error"),
]


@pytest.mark.parametrize("error,expected", OPENAI_CASES)
def test_quick_search_maps_openai_failures_to_stable_codes(
    client, monkeypatch, error, expected
):
    monkeypatch.setattr(quick_demo, "sample_frames", lambda *_a, **_k: [])
    monkeypatch.setattr(quick_demo, "openai_generate_moments", _openai_raising(error))

    response = _search(client, model="gpt-4.1-mini")

    assert response.status_code == 502
    body = response.json()
    assert body["code"] == expected
    assert body["detail"]
    assert "request_id" in body


@pytest.mark.parametrize("error,expected", OPENAI_CASES)
def test_quick_index_maps_openai_failures_to_stable_codes(
    client, monkeypatch, error, expected
):
    monkeypatch.setattr(quick_index, "sample_frames", lambda *_a, **_k: [])
    monkeypatch.setattr(
        quick_index, "openai_generate_moments", _openai_raising(error)
    )

    response = _index(client, model="gpt-4.1-mini")

    assert response.status_code == 502
    body = response.json()
    assert body["code"] == expected
    assert body["detail"]
    assert "request_id" in body


def test_drive_indexing_records_the_provider_code_per_file(client, monkeypatch):
    monkeypatch.setattr(
        drive_library,
        "list_drive_videos",
        lambda **_kwargs: {"files": [{"id": "file-1", "name": "clip.mp4"}]},
    )
    monkeypatch.setattr(drive_library, "fetch_drive_file", lambda *_a, **_k: None)
    monkeypatch.setattr(drive_library, "probe_duration", lambda _path: 10.0)

    def fail_index(**_kwargs):
        raise ProviderError(GeminiAuthenticationError("provider said no"))

    monkeypatch.setattr(drive_library, "index_video_file", fail_index)

    response = client.post(
        "/api/quick/library/index-drive",
        data={"folder": "folder-identifier-1", "api_key": "drive-key", "model": "gemini-3.1-flash-lite"},
        headers={"X-Library-Id": "browser-1"},
    )

    assert response.status_code == 200
    failed = response.json()["failed"]
    assert failed
    assert failed[0]["code"] == PROVIDER_AUTH_FAILED
    assert failed[0]["error"] == ProviderError(
        GeminiAuthenticationError("x")
    ).detail


def test_provider_key_never_reaches_the_body_or_logs(client, monkeypatch, caplog):
    raw_key = "AIza" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4"  # 30 filler characters
    error = GeminiAuthenticationError(f"request failed for key {raw_key}")
    monkeypatch.setattr(
        quick_demo, "GoogleGenAIRuntime", _gemini_runtime_raising(error)
    )

    with caplog.at_level(logging.WARNING):
        response = _search(client)

    body_text = response.text
    log_text = caplog.text
    assert raw_key not in body_text
    assert raw_key not in log_text
    assert body_text.count("[REDACTED]") >= 0  # redaction is allowed
    for start in range(0, len(raw_key) - 11):
        fragment = raw_key[start : start + 12]
        assert fragment not in body_text
        assert fragment not in log_text

    body = response.json()
    assert body["code"] == PROVIDER_AUTH_FAILED
    assert body["request_id"]
    assert body["request_id"] in log_text


def test_provider_error_messages_are_actionable_and_distinct():
    from processing_indexing.provider_errors import PROVIDER_ERROR_MESSAGES

    assert set(PROVIDER_ERROR_MESSAGES) == {
        PROVIDER_AUTH_FAILED,
        PROVIDER_QUOTA_EXCEEDED,
        PROVIDER_UNAVAILABLE,
        PROVIDER_ERROR,
    }
    messages = list(PROVIDER_ERROR_MESSAGES.values())
    assert len(set(messages)) == len(messages)
    assert "Developer page" in PROVIDER_ERROR_MESSAGES[PROVIDER_AUTH_FAILED]
    assert all(len(message) > 20 for message in messages)
