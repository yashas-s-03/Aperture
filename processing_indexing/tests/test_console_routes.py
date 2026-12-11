"""Console routes flag (D2).

When ENABLE_CONSOLE_ROUTES=false (the Docker image setting), the console/dev
routes (/api/processing/*, /api/index/*, /api/query/*, /api/test-assets)
return 404. The quick/product routes (/api/quick/*, /api/runtime/*) stay
available. Local dev keeps the default true.
"""
from __future__ import annotations

from fastapi.testclient import TestClient

from processing_indexing import debug_api
from processing_indexing.runtime_limits import enable_console_routes


def test_console_routes_enabled_by_default():
    assert enable_console_routes() is True


def test_console_routes_available_when_enabled(monkeypatch):
    monkeypatch.delenv("ENABLE_CONSOLE_ROUTES", raising=False)
    client = TestClient(debug_api.app)

    # Console routes are reachable (not 404).
    assert client.post("/api/processing/jobs", data={"configuration": "{}"}).status_code != 404
    assert client.get("/api/index/videos").status_code != 404
    assert client.post("/api/query/search", json={}).status_code != 404


def test_console_routes_return_404_when_disabled(monkeypatch):
    monkeypatch.setenv("ENABLE_CONSOLE_ROUTES", "false")
    client = TestClient(debug_api.app)

    # Console routes return 404.
    assert client.post("/api/processing/jobs", data={"configuration": "{}"}).status_code == 404
    assert client.get("/api/index/videos").status_code == 404
    assert client.post("/api/query/search", json={}).status_code == 404


def test_quick_and_runtime_routes_stay_available_when_disabled(monkeypatch):
    monkeypatch.setenv("ENABLE_CONSOLE_ROUTES", "false")
    client = TestClient(debug_api.app)

    # Quick/product routes are unaffected.
    assert client.get("/api/runtime/profiles").status_code == 200
