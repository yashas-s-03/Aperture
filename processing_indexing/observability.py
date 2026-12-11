"""Observability: request IDs, access logging, in-memory counters, readiness.

Kept deliberately small and stdlib-only. Counters are process-local, matching
the single-process design.
"""
from __future__ import annotations

import logging
import re
import threading
import time
import uuid
from collections import defaultdict
from contextvars import ContextVar
from typing import Any

logger = logging.getLogger(__name__)

_REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
_REQUEST_ID_HEADER = "x-request-id"
_request_id_var: ContextVar[str] = ContextVar("request_id")

_STARTED_AT = time.time()


def generate_request_id() -> str:
    return uuid.uuid4().hex


def current_request_id() -> str:
    """Return the request id for the current request context, or ""."""
    try:
        return _request_id_var.get("")
    except LookupError:
        return ""


def uptime_seconds() -> float:
    return time.time() - _STARTED_AT


# --- Counters -----------------------------------------------------------------

_COUNTERS: "dict[str, int]" = defaultdict(int)
_COUNTERS_LOCK = threading.Lock()


def _inc(name: str, value: int = 1) -> None:
    with _COUNTERS_LOCK:
        _COUNTERS[name] += value


def counters() -> dict[str, int]:
    with _COUNTERS_LOCK:
        return dict(_COUNTERS)


def reset_counters_for_tests() -> None:
    with _COUNTERS_LOCK:
        _COUNTERS.clear()


def inc_heavy_rate_limited() -> None:
    _inc("heavy_rate_limited_total")


def inc_heavy_concurrency_rejected() -> None:
    _inc("heavy_concurrency_rejected_total")


def inc_proxy_header_ignored() -> None:
    _inc("proxy_header_ignored_total")


def error_payload(detail: str, code: str | None = None) -> dict[str, Any]:
    """Build a safe error body that never leaks exception text.

    Always includes the current request id so clients can correlate with logs.
    """
    body: dict[str, Any] = {"detail": detail}
    if code is not None:
        body["code"] = code
    rid = current_request_id()
    if rid:
        body["request_id"] = rid
    return body


# --- Request ID / access-log middleware ---------------------------------------


class RequestIdMiddleware:
    """Accept a sane inbound X-Request-Id or generate one; echo it back."""

    def __init__(self, app: Any) -> None:
        self.app = app

    async def __call__(self, scope: dict[str, Any], receive: Any, send: Any) -> None:
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))
        raw = headers.get(b"x-request-id", b"").decode("latin-1").strip()
        request_id = raw if _REQUEST_ID_RE.match(raw) else generate_request_id()
        token = _request_id_var.set(request_id)

        async def send_with_request_id(message: dict[str, Any]) -> None:
            if message["type"] == "http.response.start":
                headers = message.setdefault("headers", [])
                headers.append((b"x-request-id", request_id.encode("latin-1")))
            await send(message)

        try:
            await self.app(scope, receive, send_with_request_id)
        finally:
            _request_id_var.reset(token)


class AccessLogMiddleware:
    """One access-log line per request: method, path, status, duration_ms."""

    def __init__(self, app: Any, log_client_ip: bool = False) -> None:
        self.app = app
        self._log_client_ip = log_client_ip

    async def __call__(self, scope: dict[str, Any], receive: Any, send: Any) -> None:
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return

        start = time.perf_counter()
        method = scope.get("method", "")
        path = scope.get("path", "")
        client = scope.get("client")
        client_ip = str(client[0]) if client else ""

        # Count X-Forwarded-For entries when client IP logging is on, so
        # operators can see how many proxies a request passed through.
        forwarded = ""
        if self._log_client_ip:
            headers = dict(scope.get("headers", []))
            forwarded = headers.get(b"x-forwarded-for", b"").decode("latin-1").strip()

        status = 500

        async def send_with_status(message: dict[str, Any]) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = int(message.get("status", 500))
            await send(message)

        try:
            await self.app(scope, receive, send_with_status)
        finally:
            duration_ms = (time.perf_counter() - start) * 1000
            status_class = f"{(status // 100)}xx"
            _inc("requests_total")
            _inc(f"requests_{status_class}")
            parts = [
                f"method={method}",
                f"path={path}",
                f"status={status}",
                f"status_class={status_class}",
                f"duration_ms={duration_ms:.1f}",
            ]
            if self._log_client_ip and client_ip:
                parts.append(f"client_ip={client_ip}")
            if self._log_client_ip and forwarded:
                xff_entries = len([part for part in forwarded.split(",") if part.strip()])
                parts.append(f"xff_entries={xff_entries}")
            rid = current_request_id()
            if rid:
                parts.append(f"request_id={rid}")
            logger.info(" ".join(parts))


# --- Readiness -----------------------------------------------------------------


def health_ready(qdrant_url: str | None, qdrant_timeout: float = 1.0) -> dict:
    """Readiness probe.

    Pings Qdrant with a short timeout only when Qdrant is configured;
    otherwise reports ready with qdrant: "not_configured".
    """

    import urllib.request

    if not qdrant_url:
        return {
            "status": "ready",
            "qdrant": "not_configured",
            "uptime_seconds": round(time.time() - _STARTED_AT, 1),
        }

    try:
        req = urllib.request.Request(f"{qdrant_url.rstrip('/')}/readyz")
        with urllib.request.urlopen(req, timeout=qdrant_timeout) as resp:
            if resp.status == 200:
                return {
                    "status": "ready",
                    "qdrant": "ok",
                    "uptime_seconds": round(time.time() - _STARTED_AT, 1),
                }
    except Exception:  # noqa: BLE001 - readiness is advisory, not a hard failure
        pass
    return {
        "status": "not_ready",
        "qdrant": "unreachable",
        "uptime_seconds": round(time.time() - _STARTED_AT, 1),
    }
