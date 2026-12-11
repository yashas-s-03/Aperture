"""Heavy-request guarding: rate limit, concurrency cap, forwarded client id.

``RATE_LIMIT_PER_MINUTE`` defaults to 30 and applies to heavy routes only.
Route classification lives in a single table so no route can silently fall
through to being throttled (or exempt) by mistake.
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.testclient import TestClient

from processing_indexing.request_guard import (
    ROUTE_CLASSES,
    HeavyRequestGate,
    RateLimiter,
    RequestGuardMiddleware,
    client_identifier,
)

HEAVY = ("/api/quick",)


def _app() -> FastAPI:
    app = FastAPI()
    app.add_middleware(RequestGuardMiddleware, route_classes=ROUTE_CLASSES)

    @app.post("/api/quick/search")
    def search():
        return {"ok": True}

    @app.get("/health")
    def health():
        return {"ok": True}

    return app


def _job_app() -> FastAPI:
    app = FastAPI()
    app.add_middleware(RequestGuardMiddleware, route_classes=ROUTE_CLASSES)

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


def test_rate_limit_defaults_to_thirty(monkeypatch):
    monkeypatch.delenv("RATE_LIMIT_PER_MINUTE", raising=False)
    client = TestClient(_app())
    # Thirty requests are allowed, the thirty-first is refused.
    for _ in range(30):
        assert client.post("/api/quick/search").status_code == 200
    assert client.post("/api/quick/search").status_code == 429


def test_rate_limit_can_be_disabled(monkeypatch):
    monkeypatch.setenv("RATE_LIMIT_PER_MINUTE", "0")
    client = TestClient(_app())
    for _ in range(5):
        assert client.post("/api/quick/search").status_code == 200


def test_non_heavy_routes_are_never_rate_limited(monkeypatch):
    monkeypatch.setenv("RATE_LIMIT_PER_MINUTE", "1")
    client = TestClient(_app())
    # The first request is allowed (budget starts empty), the second refused.
    assert client.post("/api/quick/search").status_code == 200
    assert client.post("/api/quick/search").status_code == 429
    # Health is exempt: it stays reachable even when the budget is spent.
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
    # TRUSTED_PROXY_HOPS defaults to 1: take the rightmost entry.
    assert client_identifier(scope) == "10.0.0.1"


def test_client_identifier_trusted_proxy_hops_skips_right_entries(monkeypatch):
    monkeypatch.setenv("TRUST_PROXY_HEADERS", "true")
    monkeypatch.setenv("TRUSTED_PROXY_HOPS", "2")
    scope = {
        "client": ("10.0.0.1", 1234),
        "headers": [(b"x-forwarded-for", b"1.2.3.4, 5.6.7.8, 9.10.11.12")],
    }
    # 2 positions from the right: entries[-2] = "5.6.7.8".
    assert client_identifier(scope) == "5.6.7.8"


def test_client_identifier_invalid_forwarded_for_falls_back_to_peer(monkeypatch):
    monkeypatch.setenv("TRUST_PROXY_HEADERS", "true")
    scope = {
        "client": ("10.0.0.1", 1234),
        "headers": [(b"x-forwarded-for", b"not-an-ip")],
    }
    assert client_identifier(scope) == "10.0.0.1"


def test_client_identifier_short_forwarded_for_falls_back_to_peer(monkeypatch):
    monkeypatch.setenv("TRUST_PROXY_HEADERS", "true")
    monkeypatch.setenv("TRUSTED_PROXY_HOPS", "5")
    scope = {
        "client": ("10.0.0.1", 1234),
        "headers": [(b"x-forwarded-for", b"203.0.113.9")],
    }
    assert client_identifier(scope) == "10.0.0.1"


def test_client_identifier_warns_when_proxy_headers_off(monkeypatch, caplog):
    monkeypatch.delenv("TRUST_PROXY_HEADERS", raising=False)
    # Reset the module-level warning flag so the warning fires.
    import processing_indexing.request_guard as rg

    rg._WARNED_PROXY_HEADERS_OFF = False
    scope = {
        "client": ("10.0.0.1", 1234),
        "headers": [(b"x-forwarded-for", b"203.0.113.9")],
    }
    with caplog.at_level("WARNING", logger="processing_indexing.request_guard"):
        assert client_identifier(scope) == "10.0.0.1"
    assert "TRUST_PROXY_HEADERS is off" in caplog.text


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
    middleware = RequestGuardMiddleware(app=None, route_classes=ROUTE_CLASSES)

    assert middleware._is_heavy({"path": "/api/processing/jobs", "method": "POST"})
    assert not middleware._is_heavy(
        {"path": "/api/processing/jobs/abc", "method": "GET"}
    )
    assert not middleware._is_heavy(
        {"path": "/api/processing/jobs/abc/cancel", "method": "POST"}
    )


def test_every_route_is_classified():
    """Enumerate every route (including mounted routers) and assert the
    classification is consistent with the route table. This prevents the
    status-polling regression where a cheap read route was accidentally
    throttled."""
    from processing_indexing.debug_api import app

    middleware = RequestGuardMiddleware(app=None, route_classes=ROUTE_CLASSES)

    expected_heavy = {
        ("POST", "/api/quick/search"),
        ("POST", "/api/quick/index"),
        ("POST", "/api/quick/voice-query"),
        ("POST", "/api/quick/library/index-drive"),
        ("POST", "/api/quick/library/search"),
        ("POST", "/api/processing/jobs"),
        ("POST", "/api/processing/jobs/{job_id}/start"),
        ("POST", "/api/processing/jobs/{job_id}/windows/{window_index}/evaluation"),
        ("POST", "/api/query/search"),
        ("POST", "/api/query/verify"),
    }
    expected_exempt = {
        ("GET", "/api/runtime/profiles"),
        ("GET", "/api/query/health"),
        ("GET", "/api/diagnostics/library"),
        ("POST", "/api/processing/jobs/{job_id}/cancel"),
    }

    classified: dict[tuple[str, str], str] = {}

    def walk(routes):
        for route in routes:
            path = getattr(route, "path", None)
            methods = getattr(route, "methods", None)
            if path is None:
                # Mounted router: recurse into original_router.routes.
                original = getattr(route, "original_router", None)
                if original is not None:
                    child_routes = getattr(original, "routes", None)
                    if child_routes:
                        walk(child_routes)
                continue
            for method in (methods or {"GET"}):
                classified[(method, path)] = middleware._route_class(
                    {"path": path, "method": method}
                )

    walk(app.routes)

    # Every route must classify to one of the three classes.
    bad = {k: v for k, v in classified.items() if v not in {"heavy", "light", "exempt"}}
    assert not bad, f"unclassified routes: {bad}"

    # Heavy routes are exactly the expected set.
    actual_heavy = {k for k, v in classified.items() if v == "heavy"}
    assert actual_heavy == expected_heavy, (
        f"heavy routes changed:\n  extra:   {sorted(actual_heavy - expected_heavy)}\n"
        f"  missing: {sorted(expected_heavy - actual_heavy)}"
    )

    # Key exempt routes stay exempt.
    for route in expected_exempt:
        assert classified.get(route) == "exempt", route

    # Probe, observability and limits routes are explicitly covered: the
    # readiness probe must never be throttled, while the cheap runtime reads
    # stay light.
    assert classified.get(("GET", "/health/ready")) == "exempt"
    assert classified.get(("GET", "/api/runtime/metrics")) == "light"
    assert classified.get(("GET", "/api/runtime/limits")) == "light"
