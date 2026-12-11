"""Guard media-heavy endpoints with a rate limit and a concurrency cap.

Both limits are process-local, matching the app's single-process design. The
goal is not perfect fairness but preventing one client (or a burst) from
exhausting provider quota or RAM.

Routes are classified into three classes (see :data:`ROUTE_CLASSES`):

* ``heavy`` - media-heavy work that consumes the per-client rate budget and
  the in-flight concurrency slot.
* ``light`` - read-only inspection that is cheap but still tracked.
* ``exempt`` - never throttled (health probes, SSE streams, byte-range media
  reads, static assets, cancellations).

Only ``heavy`` routes are subject to the rate limit and concurrency cap.
Routes whose path ends with an entry in ``EXEMPT_SUFFIXES`` (for example
``/cancel``) are always exempt regardless of their prefix.
"""

from __future__ import annotations

import ipaddress
import logging
import threading
import time
from collections import deque
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any

from fastapi.responses import JSONResponse

from .observability import (
    inc_heavy_concurrency_rejected,
    inc_heavy_rate_limited,
    inc_proxy_header_ignored,
)
from .runtime_limits import (
    max_concurrent_heavy_requests,
    rate_limit_per_minute,
    trusted_proxy_hops,
    trust_proxy_headers,
)

logger = logging.getLogger(__name__)

_WINDOW_SECONDS = 60.0

# Paths ending in one of these suffixes are never throttled, regardless of
# their method or prefix.  Cancellations, SSE streams, byte-range media
# reads and clip playback are all cheap to open.
EXEMPT_SUFFIXES = (
    "/cancel",
    "/events",
    "/video",
    "/media",
    "/clip/",
)


@dataclass(frozen=True)
class RouteClass:
    """One entry in the route-classification table."""

    prefix: str
    # ``None`` means the class applies to every HTTP method; otherwise only
    # the listed methods are classified this way.
    methods: frozenset[str] | None
    klass: str  # "heavy", "light", or "exempt"
    reason: str


# Route-class table. Entries are checked in order; the first matching entry
# wins. ``/api/processing/jobs`` (no trailing slash) matches only the exact
# create path, so cancellations under ``/api/processing/jobs/{id}/cancel``
# are not caught by it.
ROUTE_CLASSES: tuple[RouteClass, ...] = (
    # --- Heavy: media-heavy work that consumes rate budget and concurrency. ---
    RouteClass("/api/quick/search", None, "heavy", "video search calls the model"),
    RouteClass("/api/quick/index", None, "heavy", "video indexing calls the model"),
    RouteClass("/api/quick/voice-query", None, "heavy", "voice calls the model"),
    RouteClass("/api/quick/library/index-drive", None, "heavy", "Drive indexing calls the model"),
    RouteClass("/api/quick/library/search", None, "heavy", "library search reads the index"),
    RouteClass(
        "/api/processing/jobs",
        frozenset({"POST"}),
        "heavy",
        "job creation/start/evaluation runs processing",
    ),
    RouteClass("/api/query/search", None, "heavy", "retrieval calls encoders and Qdrant"),
    RouteClass("/api/query/verify", None, "heavy", "verification calls the VLM"),
    # --- Light: cheap read-only inspection, tracked but never throttled. ---
    RouteClass(
        "/api/processing/jobs",
        frozenset({"GET", "PUT", "DELETE", "PATCH", "OPTIONS"}),
        "light",
        "job status polling is cheap",
    ),
    RouteClass("/api/runtime/session", None, "light", "session CRUD is cheap"),
    RouteClass("/api/index/windows", None, "light", "index listing is read-only"),
    RouteClass("/api/index/videos", None, "light", "index listing is read-only"),
    RouteClass("/api/quick/library/videos", None, "light", "library listing is read-only"),
    # --- Exempt: never throttled. ---
    RouteClass("/health", None, "exempt", "liveness/readiness probe"),
    RouteClass("/api/runtime/profiles", None, "exempt", "profile list is cheap"),
    RouteClass("/api/query/health", None, "exempt", "query health is cheap"),
    RouteClass("/api/diagnostics/library", None, "exempt", "library diagnostics are read-only"),
    RouteClass("/api/test-assets", None, "exempt", "static test assets"),
    RouteClass("/api/quick/library/media", None, "exempt", "media playback is a byte-range read"),
    RouteClass("/clip/", None, "exempt", "clip playback is a byte-range read"),
)


class RateLimiter:
    """Sliding-window per-client counter."""

    def __init__(self, window_seconds: float = _WINDOW_SECONDS) -> None:
        self._window = window_seconds
        self._hits: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    def allow(self, client: str, limit: int) -> bool:
        """Return True and record a hit, or False when the budget is spent.

        A non-positive ``limit`` disables limiting and records nothing.
        """

        if limit <= 0:
            return True
        now = time.monotonic()
        cutoff = now - self._window
        with self._lock:
            hits = self._hits.setdefault(client, deque())
            while hits and hits[0] <= cutoff:
                hits.popleft()
            if len(hits) >= limit:
                return False
            hits.append(now)
            if len(self._hits) > 4096:
                self._prune_locked(cutoff)
            return True

    def _prune_locked(self, cutoff: float) -> None:
        for client, hits in tuple(self._hits.items()):
            while hits and hits[0] <= cutoff:
                hits.popleft()
            if not hits:
                del self._hits[client]


class HeavyRequestGate:
    """Counts in-flight heavy requests and refuses when the cap is reached."""

    def __init__(self) -> None:
        self._in_flight = 0
        self._lock = threading.Lock()

    def try_enter(self, limit: int) -> bool:
        with self._lock:
            if self._in_flight >= max(1, limit):
                return False
            self._in_flight += 1
            return True

    def leave(self) -> None:
        with self._lock:
            if self._in_flight > 0:
                self._in_flight -= 1


_WARNED_PROXY_HEADERS_OFF = False


def client_identifier(scope: dict[str, Any]) -> str:
    """Identify a client without trusting spoofable headers by default.

    When ``TRUST_PROXY_HEADERS`` is enabled, the rightmost
    ``TRUSTED_PROXY_HOPS`` entry of ``X-Forwarded-For`` is used (counting from
    the right, i.e. closest to this server), validated with
    :mod:`ipaddress`.  Missing, short, or invalid values fall back to the
    socket peer.

    When ``TRUST_PROXY_HEADERS`` is off but a request carries
    ``X-Forwarded-For``, a single warning is logged per process and
    ``proxy_header_ignored_total`` is incremented: every client then shares
    one rate-limit bucket.
    """

    global _WARNED_PROXY_HEADERS_OFF

    headers = dict(scope.get("headers", []))
    forwarded = headers.get(b"x-forwarded-for", b"").decode("latin-1").strip()

    if trust_proxy_headers():
        hops = trusted_proxy_hops()
        entries = [part.strip() for part in forwarded.split(",") if part.strip()]
        # Count from the right: closest to this server first.
        index = len(entries) - hops
        if index < 0:
            # Not enough entries: fall back to the socket peer.
            pass
        else:
            candidate = entries[index]
            try:
                ipaddress.ip_address(candidate)
                return candidate
            except ValueError:
                pass
    else:
        if forwarded and not _WARNED_PROXY_HEADERS_OFF:
            logger.warning(
                "requests arrive via a proxy but TRUST_PROXY_HEADERS is off; "
                "all clients share one rate-limit bucket"
            )
            inc_proxy_header_ignored()
            _WARNED_PROXY_HEADERS_OFF = True

    client = scope.get("client")
    if client:
        return str(client[0])
    return "unknown"


_MIDDLEWARE_INSTANCES: list["RequestGuardMiddleware"] = []


def reset_rate_limit_state() -> None:
    """Clear limiter and gate state for every built middleware instance.

    The service builds one long-lived app, so without this hook a fast test
    run can spend the shared per-client budget and make unrelated tests fail
    with 429.  Tests call it between cases; production never does.
    """

    for middleware in _MIDDLEWARE_INSTANCES:
        middleware.reset()


class RequestGuardMiddleware:
    """ASGI middleware applying the rate limit and concurrency cap."""

    def __init__(
        self,
        app: Any,
        *,
        route_classes: Iterable[RouteClass] = ROUTE_CLASSES,
        exclude_suffixes: Iterable[str] = EXEMPT_SUFFIXES,
    ) -> None:
        self.app = app
        self._route_classes = tuple(route_classes)
        self._exclude_suffixes = tuple(exclude_suffixes)
        self._limiter = RateLimiter()
        self._gate = HeavyRequestGate()
        _MIDDLEWARE_INSTANCES.append(self)

    def reset(self) -> None:
        """Drop recorded hits and in-flight counts."""

        self._limiter = RateLimiter()
        self._gate = HeavyRequestGate()

    def _route_class(self, scope: dict[str, Any]) -> str:
        """Classify one request as ``heavy``, ``light`` or ``exempt``."""

        path = scope.get("path", "")
        if path.endswith(self._exclude_suffixes):
            return "exempt"
        method = str(scope.get("method", "")).upper()
        for route_class in self._route_classes:
            if path.startswith(route_class.prefix) and (
                route_class.methods is None or method in route_class.methods
            ):
                return route_class.klass
        # Anything not listed in the table is treated as light: cheap and never
        # throttled. The route-enumeration test asserts every route is reached
        # by exactly one table entry so nothing silently falls through.
        return "light"

    def _is_heavy(self, scope: dict[str, Any]) -> bool:
        return self._route_class(scope) == "heavy"

    async def __call__(self, scope: dict[str, Any], receive: Any, send: Any) -> None:
        if scope.get("type") != "http" or not self._is_heavy(scope):
            await self.app(scope, receive, send)
            return

        client = client_identifier(scope)
        if not self._limiter.allow(client, rate_limit_per_minute()):
            inc_heavy_rate_limited()
            response = JSONResponse(
                {"detail": "Too many requests. Try again in a minute.", "code": "rate_limited"},
                status_code=429,
                headers={"Retry-After": "60"},
            )
            await response(scope, receive, send)
            return

        if not self._gate.try_enter(max_concurrent_heavy_requests()):
            inc_heavy_concurrency_rejected()
            response = JSONResponse(
                {
                    "detail": (
                        "The server is busy with other video requests. "
                        "Try again shortly."
                    ),
                    "code": "server_busy",
                },
                status_code=503,
                headers={"Retry-After": "5"},
            )
            await response(scope, receive, send)
            return

        try:
            await self.app(scope, receive, send)
        finally:
            self._gate.leave()


class SecurityHeadersMiddleware:
    """Adds security headers to every response.

    X-Content-Type-Options: nosniff prevents MIME-type sniffing.
    Referrer-Policy: strict-origin-when-cross-origin sends only the origin
    on cross-origin requests, protecting query URLs and keys in Referer.
    X-Frame-Options: DENY prevents clickjacking via iframes.
    Permissions-Policy allows microphone access so the Vite app can record
    audio for voice search.
    """

    def __init__(self, app: Any) -> None:
        self.app = app

    async def __call__(self, scope: dict[str, Any], receive: Any, send: Any) -> None:
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return

        async def send_with_headers(message: dict[str, Any]) -> None:
            if message["type"] == "http.response.start":
                headers = message.setdefault("headers", [])
                headers.extend(
                    [
                        (b"x-content-type-options", b"nosniff"),
                        (b"referrer-policy", b"strict-origin-when-cross-origin"),
                        (b"x-frame-options", b"DENY"),
                        (
                            b"permissions-policy",
                            b"microphone=(), camera=(), geolocation=()",
                        ),
                    ]
                )
            await send(message)

        await self.app(scope, receive, send_with_headers)
