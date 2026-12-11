"""Server-configured provider keys are opt-in.

A public deployment that happens to have GEMINI_API_KEY in its environment
should not silently spend the owner's quota for every anonymous visitor. A key
supplied by the caller is always accepted; a server key requires
ALLOW_SERVER_API_KEY=true.
"""
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from processing_indexing import debug_api, drive_connector, drive_library, quick_demo
from processing_indexing.gemini_runtime import GeminiRuntimeError


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch):
    for name in ("ALLOW_SERVER_API_KEY", "GEMINI_API_KEY", "OPENAI_API_KEY", "GOOGLE_API_KEY"):
        monkeypatch.delenv(name, raising=False)


def test_supplied_key_is_always_used(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "server-key")
    assert quick_demo.resolve_api_key("caller-key") == "caller-key"


def test_server_key_is_refused_by_default(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "server-key")
    with pytest.raises(HTTPException) as caught:
        quick_demo.resolve_api_key(None)
    assert caught.value.status_code == 400
    assert "ALLOW_SERVER_API_KEY" in caught.value.detail


def test_server_key_is_used_when_opted_in(monkeypatch):
    monkeypatch.setenv("ALLOW_SERVER_API_KEY", "true")
    monkeypatch.setenv("GEMINI_API_KEY", "server-key")
    assert quick_demo.resolve_api_key(None) == "server-key"


def test_openai_server_key_follows_the_same_policy(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "server-openai")
    with pytest.raises(HTTPException):
        quick_demo.resolve_api_key(None, "gpt-4.1-mini")
    monkeypatch.setenv("ALLOW_SERVER_API_KEY", "true")
    assert quick_demo.resolve_api_key(None, "gpt-4.1-mini") == "server-openai"


def test_drive_server_key_is_refused_by_default(monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "server-google")
    with pytest.raises(HTTPException) as caught:
        drive_connector.drive_api_key(None)
    assert "ALLOW_SERVER_API_KEY" in caught.value.detail


def test_drive_server_key_is_used_when_opted_in(monkeypatch):
    monkeypatch.setenv("ALLOW_SERVER_API_KEY", "true")
    monkeypatch.setenv("GOOGLE_API_KEY", "server-google")
    assert drive_connector.drive_api_key(None) == "server-google"


def test_search_resolves_the_provider_key_once(monkeypatch, tmp_path):
    """Resolving twice would charge the server-key budget twice per search.

    With SERVER_KEY_DAILY_REQUESTS=1 the second resolution would answer 429
    before the model ever runs.
    """

    resolved: list[str] = []

    def fake_resolve(*_args, **_kwargs):
        resolved.append("call")
        return "test-key"

    monkeypatch.setattr(quick_demo, "resolve_api_key", fake_resolve)
    monkeypatch.setattr(quick_demo, "CLIP_ROOT", tmp_path / "clips")
    monkeypatch.setattr(quick_demo, "probe_duration", lambda _path: 10.0)
    monkeypatch.setattr(quick_demo, "should_chunk", lambda _duration: False)
    monkeypatch.setattr(quick_demo, "_cut_clip", lambda *_a, **_k: False)

    class FailingRuntime:
        def __init__(self, *_args, **_kwargs):
            pass

        def generate_json(self, **_kwargs):
            raise GeminiRuntimeError("provider said something odd")

    monkeypatch.setattr(quick_demo, "GoogleGenAIRuntime", FailingRuntime)

    client = TestClient(debug_api.app, raise_server_exceptions=False)
    response = client.post(
        "/api/quick/search",
        files={"video": ("clip.mp4", b"not-a-real-video", "video/mp4")},
        data={"query": "red car", "model": "gemini-3.1-flash-lite"},
    )

    assert response.status_code == 502
    assert len(resolved) == 1


def test_drive_indexing_accepts_a_supplied_model_key(monkeypatch, tmp_path):
    """A Drive-only key must not force the server's model key.

    Drive indexing needs two keys: the Google key for the folder and the model
    key for the descriptions.  The UI has the latter in its model settings, so
    the route must accept it instead of always resolving the server key.
    """

    seen: dict[str, str] = {}

    monkeypatch.setattr(
        drive_library,
        "list_drive_videos",
        lambda **_kwargs: {"files": [{"id": "file-1", "name": "clip.mp4"}]},
    )
    monkeypatch.setattr(drive_library, "fetch_drive_file", lambda *_a, **_k: None)
    monkeypatch.setattr(drive_library, "probe_duration", lambda _path: 10.0)
    monkeypatch.setattr(drive_library, "CLIP_ROOT", tmp_path / "clips")

    def fake_index(**kwargs):
        seen["api_key"] = kwargs["api_key"]
        return {"windows": []}

    monkeypatch.setattr(drive_library, "index_video_file", fake_index)

    client = TestClient(debug_api.app, raise_server_exceptions=False)
    response = client.post(
        "/api/quick/library/index-drive",
        data={
            "folder": "folder-identifier-1",
            "api_key": "drive-key",
            "model_api_key": "user-gemini-key",
            "model": "gemini-3.1-flash-lite",
        },
        headers={"X-Library-Id": "browser-supplied-model-key"},
    )

    assert response.status_code == 200
    assert seen["api_key"] == "user-gemini-key"
