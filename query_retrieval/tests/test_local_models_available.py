"""Honest capability for the local query stack (D7).

The Docker image does not ship torch/transformers, so the local query routes
must report themselves as unavailable rather than leaking exception text.
"""
from __future__ import annotations

from fastapi.testclient import TestClient

from query_retrieval import api


def test_local_models_available_reports_false_when_torch_missing(monkeypatch):
    import builtins

    real_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name == "torch":
            raise ImportError("No module named 'torch'")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)
    # Force a fresh evaluation by clearing any cached import.
    assert api.local_models_available() is False


def test_health_reports_local_models_available(monkeypatch):
    monkeypatch.setattr(api, "local_models_available", lambda: False)
    client = TestClient(api.app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["local_models_available"] is False


def test_search_returns_503_with_local_models_unavailable_code(monkeypatch):
    monkeypatch.setattr(api, "local_models_available", lambda: False)
    client = TestClient(api.app)

    response = client.post(
        "/search",
        json={"query": "red car", "top_k": 5},
    )
    assert response.status_code == 503
    body = response.json()
    assert body["code"] == "local_models_unavailable"
    # No exception text, module names, or traceback details leak.
    detail = body["detail"].lower()
    assert "modulenotfounderror" not in detail
    assert "torch" not in detail
    assert "transformers" not in detail
    assert "traceback" not in detail


def test_verify_returns_503_with_local_models_unavailable_code(monkeypatch):
    monkeypatch.setattr(api, "local_models_available", lambda: False)
    monkeypatch.setattr(api.config, "ENABLE_VERIFICATION", True)
    client = TestClient(api.app)

    response = client.post(
        "/verify",
        json={
            "query": "red car",
            "candidate_ids": [],
            "verification": {"provider": "none"},
        },
    )
    assert response.status_code == 503
    body = response.json()
    assert body["code"] == "local_models_unavailable"
