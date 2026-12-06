"""Heavy-request guarding: rate limit, concurrency cap, forwarded client id."""
from fastapi import FastAPI
from fastapi.testclient import TestClient

from processing_indexing.request_guard import (
    HeavyRequestGate,
    RateLimiter,
    RequestGuardMiddleware,
    client_identifier,
)

HEAVY = ("/api/quick",)


def _app() -> FastAPI:
    app = FastAPI()
    app.add_middleware(RequestGuardMiddleware, heavy_prefixes=HEAVY)

    @app.post("/api/quick/search")
    def search():
        return {"ok": True}

    @app.get("/health")
    def health():
        return {"ok": True}

    return app


def _job_app() -> FastAPI:
    app = FastAPI()
    app.add_middleware(
        RequestGuardMiddleware,
        heavy_prefixes=("/api/processing/jobs",),
        heavy_methods={"/api/processing/jobs": ("POST",)},
    )

    @app.post("/api/processing/jobs")
    def create_job():
        return {"ok": True}

    @app.get("/api/processing/jobs/{job_id}")
    def job_status(job_id: str):
        return {"ok": True}

    @app.post("/api/processing/jobs/{job_id}/cancel")
    def cancel(job_id: str):
        return {"ok": True}

    return app


def test_rate_limit_returns_429_after_the_budget(monkeypatch):
    monkeypatch.setenv("RATE_LIMIT_PER_MINUTE", "2")
    client = TestClient(_app())

    assert client.post("/api/quick/search").status_code == 200
    assert client.post("/api/quick/search").status_code == 200
    response = client.post("/api/quick/search")
    assert response.status_code == 429
    assert response.headers["retry-after"] == "60"


def test_rate_limit_disabled_by_default(monkeypatch):
    monkeypatch.delenv("RATE_LIMIT_PER_MINUTE", raising=False)
    client = TestClient(_app())
    for _ in range(5):
        assert client.post("/api/quick/search").status_code == 200


def test_non_heavy_routes_are_never_rate_limited(monkeypatch):
    monkeypatch.setenv("RATE_LIMIT_PER_MINUTE", "1")
    client = TestClient(_app())
    client.post("/api/quick/search")
    assert client.post("/api/quick/search").status_code == 429
    for _ in range(3):
        assert client.get("/health").status_code == 200


def test_rate_limiter_counts_each_client_separately():
    limiter = RateLimiter()
    assert limiter.allow("a", 1) is True
    assert limiter.allow("a", 1) is False
    assert limiter.allow("b", 1) is True


def test_gate_admits_only_up_to_the_cap():
    gate = HeavyRequestGate()
    assert gate.try_enter(1) is True
    assert gate.try_enter(1) is False
    gate.leave()
    assert gate.try_enter(1) is True


def test_client_identifier_ignores_forwarded_header_by_default(monkeypatch):
    monkeypatch.delenv("TRUST_PROXY_HEADERS", raising=False)
    scope = {
        "client": ("10.0.0.1", 1234),
        "headers": [(b"x-forwarded-for", b"203.0.113.9")],
    }
    assert client_identifier(scope) == "10.0.0.1"


def test_client_identifier_honours_forwarded_header_when_enabled(monkeypatch):
    monkeypatch.setenv("TRUST_PROXY_HEADERS", "true")
    scope = {
        "client": ("10.0.0.1", 1234),
        "headers": [(b"x-forwarded-for", b"203.0.113.9, 10.0.0.1")],
    }
    assert client_identifier(scope) == "203.0.113.9"


def test_polling_a_job_does_not_spend_the_heavy_budget(monkeypatch):
    monkeypatch.setenv("RATE_LIMIT_PER_MINUTE", "1")
    client = TestClient(_job_app())

    assert client.post("/api/processing/jobs").status_code == 200
    # The processing UI polls status every second; that must stay cheap.
    for _ in range(5):
        assert client.get("/api/processing/jobs/abc").status_code == 200
    assert client.post("/api/processing/jobs").status_code == 429


def test_cancel_is_excluded_from_the_heavy_budget(monkeypatch):
    monkeypatch.setenv("RATE_LIMIT_PER_MINUTE", "1")
    client = TestClient(_job_app())

    assert client.post("/api/processing/jobs/abc/cancel").status_code == 200
    assert client.post("/api/processing/jobs/abc/cancel").status_code == 200


def test_heavy_matching_is_method_aware():
    middleware = RequestGuardMiddleware(
        app=None,
        heavy_prefixes=("/api/processing/jobs",),
        heavy_methods={"/api/processing/jobs": ("POST",)},
    )

    assert middleware._is_heavy({"path": "/api/processing/jobs", "method": "POST"})
    assert not middleware._is_heavy(
        {"path": "/api/processing/jobs/abc", "method": "GET"}
    )
