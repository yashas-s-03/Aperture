"""Observability: request IDs, access logging, counters, readiness."""
from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.testclient import TestClient

from processing_indexing import debug_api
from processing_indexing.observability import (
    AccessLogMiddleware,
    current_request_id,
    generate_request_id,
    health_ready,
    reset_counters_for_tests,
)


def test_generate_request_id_is_hex():
    rid = generate_request_id()
    assert len(rid) == 32
    int(rid, 16)


def test_current_request_id_is_empty_outside_request():
    reset_counters_for_tests()
    assert current_request_id() == ""


def test_health_ready_without_qdrant():
    result = health_ready(None)
    assert result["status"] == "ready"
    assert result["qdrant"] == "not_configured"
    assert "uptime_seconds" in result


def test_request_id_middleware_echoes_header():
    app = FastAPI()

    @app.get("/test")
    def test_route():
        return {"ok": True}

    app.add_middleware(
        __import__("processing_indexing.observability", fromlist=["RequestIdMiddleware"]).RequestIdMiddleware
    )

    client = TestClient(app)
    rid = "abc123def456"
    response = client.get("/test", headers={"x-request-id": rid})
    assert response.status_code == 200
    assert response.headers["x-request-id"] == rid


def test_request_id_middleware_generates_when_missing():
    app = FastAPI()

    @app.get("/test")
    def test_route():
        return {"ok": True}

    RequestIdMiddleware = __import__(
        "processing_indexing.observability", fromlist=["RequestIdMiddleware"]
    ).RequestIdMiddleware
    app.add_middleware(RequestIdMiddleware)

    client = TestClient(app)
    response = client.get("/test")
    assert response.status_code == 200
    rid = response.headers["x-request-id"]
    assert len(rid) == 32


def test_runtime_metrics_endpoint_requires_enable_metrics(monkeypatch):
    monkeypatch.setattr("processing_indexing.runtime_limits.enable_metrics", lambda: False)
    client = TestClient(debug_api.app)
    response = client.get("/api/runtime/metrics")
    assert response.status_code == 404


def test_health_ready_endpoint(monkeypatch):
    monkeypatch.setattr("processing_indexing.debug_api.health_ready", lambda *a, **k: {"status": "ready", "qdrant": "not_configured"})
    client = TestClient(debug_api.app)
    response = client.get("/health/ready")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ready"
    assert body["qdrant"] == "not_configured"


def test_runtime_limits_endpoint_returns_numbers():
    client = TestClient(debug_api.app)
    response = client.get("/api/runtime/limits")
    assert response.status_code == 200
    body = response.json()
    assert isinstance(body["max_upload_mb"], (int, float))
    assert isinstance(body["max_video_minutes"], (int, float))
    assert isinstance(body["server_key_available"], bool)
    assert isinstance(body["clip_ttl_minutes"], (int, float))


def test_upload_too_large_error_code(monkeypatch, tmp_path):
    from processing_indexing.upload_guard import UploadTooLargeError

    monkeypatch.setenv("MAX_UPLOAD_MB", "1")
    err = UploadTooLargeError()
    assert err.code == "upload_too_large"


def test_video_too_long_error_code():
    from processing_indexing.quick_demo import VideoTooLongError

    err = VideoTooLongError(120)
    assert err.code == "video_too_long"
    assert err.status_code == 413


def test_access_log_includes_xff_entries(caplog):
    """xff_entries is logged when LOG_CLIENT_IP is on and X-Forwarded-For is present."""
    app = FastAPI()

    @app.get("/test")
    def test_route():
        return {"ok": True}

    app.add_middleware(AccessLogMiddleware, log_client_ip=True)

    client = TestClient(app)
    with caplog.at_level(logging.INFO, logger="processing_indexing.observability"):
        client.get("/test", headers={"x-forwarded-for": "203.0.113.10, 203.0.113.20, 203.0.113.30"})

    assert any("xff_entries=3" in record.getMessage() for record in caplog.records)


def test_access_log_omits_xff_entries_without_forwarded_for(caplog):
    """No xff_entries when LOG_CLIENT_IP is on but no X-Forwarded-For header."""
    app = FastAPI()

    @app.get("/test")
    def test_route():
        return {"ok": True}

    app.add_middleware(AccessLogMiddleware, log_client_ip=True)

    client = TestClient(app)
    with caplog.at_level(logging.INFO, logger="processing_indexing.observability"):
        client.get("/test")

    assert not any("xff_entries" in record.getMessage() for record in caplog.records)


def test_access_log_omits_xff_entries_when_log_client_ip_off(caplog):
    """No xff_entries when LOG_CLIENT_IP is off even with X-Forwarded-For header."""
    app = FastAPI()

    @app.get("/test")
    def test_route():
        return {"ok": True}

    app.add_middleware(AccessLogMiddleware, log_client_ip=False)

    client = TestClient(app)
    with caplog.at_level(logging.INFO, logger="processing_indexing.observability"):
        client.get("/test", headers={"x-forwarded-for": "203.0.113.10"})

    assert not any("xff_entries" in record.getMessage() for record in caplog.records)


def test_access_log_counts_forwarded_hops_without_logging_addresses(caplog):
    """The hop count is diagnostic; the addresses themselves never reach a log."""
    app = FastAPI()

    @app.get("/test")
    def test_route():
        return {"ok": True}

    app.add_middleware(AccessLogMiddleware, log_client_ip=True)

    client = TestClient(app)
    addresses = ["203.0.113.10", "198.51.100.20", "192.0.2.30"]
    with caplog.at_level(logging.INFO, logger="processing_indexing.observability"):
        client.get("/test", headers={"x-forwarded-for": ", ".join(addresses)})

    lines = [record.getMessage() for record in caplog.records]
    line = next(message for message in lines if "xff_entries=" in message)
    assert "xff_entries=3" in line
    assert all(address not in line for address in addresses)
