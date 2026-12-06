"""Server-configured provider keys are opt-in.

A public deployment that happens to have GEMINI_API_KEY in its environment
should not silently spend the owner's quota for every anonymous visitor. A key
supplied by the caller is always accepted; a server key requires
ALLOW_SERVER_API_KEY=true.
"""
import pytest
from fastapi import HTTPException

from processing_indexing import drive_connector, quick_demo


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
