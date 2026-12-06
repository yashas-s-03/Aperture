"""Guard media-heavy endpoints with a rate limit and a concurrency cap.

Both limits are process-local, matching the app's single-process design. The
goal is not perfect fairness but preventing one client (or a burst) from
exhausting provider quota or RAM. Non-heavy routes such as health and static
assets are never throttled.
"""
from __future__ import annotations

import threading
import time
from collections import deque
from collections.abc import Collection, Iterable, Mapping
from typing import Any

from fastapi.responses import JSONResponse

from .runtime_limits import (
    max_concurrent_heavy_requests,
    rate_limit_per_minute,
    trust_proxy_headers,
)

_WINDOW_SECONDS = 60.0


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


def client_identifier(scope: dict[str, Any]) -> str:
    """Identify a client without trusting spoofable headers by default."""

    if trust_proxy_headers():
        for name, value in scope.get("headers", []):
            if name.lower() == b"x-forwarded-for":
                first = value.decode("latin-1").split(",")[0].strip()
                if first:
                    return first
    client = scope.get("client")
    if client:
        return str(client[0])
    return "unknown"


class RequestGuardMiddleware:
    """ASGI middleware applying the rate limit and concurrency cap."""

    def __init__(
        self,
        app: Any,
        *,
        heavy_prefixes: Iterable[str],
        exclude_suffixes: Iterable[str] = ("/events", "/video", "/cancel"),
        heavy_methods: Mapping[str, Collection[str]] | None = None,
    ) -> None:
        self.app = app
        self._prefixes = tuple(heavy_prefixes)
        self._exclude_suffixes = tuple(exclude_suffixes)
        # A prefix can mix cheap reads with expensive writes. The processing
        # job routes are one example: the UI polls job status every second,
        # but only creating or starting a job actually does heavy work.
        self._heavy_methods = {
            prefix: frozenset(method.upper() for method in methods)
            for prefix, methods in (heavy_methods or {}).items()
        }
        self._limiter = RateLimiter()
        self._gate = HeavyRequestGate()

    def _matching_prefix(self, path: str) -> str | None:
        for prefix in self._prefixes:
            if path.startswith(prefix):
                return prefix
        return None

    def _is_heavy(self, scope: dict[str, Any]) -> bool:
        path = scope.get("path", "")
        prefix = self._matching_prefix(path)
        if prefix is None:
            return False
        # Long-lived SSE streams, byte-range media reads, and cancellations
        # are cheap to open and must not consume a heavy slot or the
        # one-minute budget.
        if path.endswith(self._exclude_suffixes):
            return False
        methods = self._heavy_methods.get(prefix)
        if methods is not None and str(scope.get("method", "")).upper() not in methods:
            return False
        return True

    async def __call__(self, scope: dict[str, Any], receive: Any, send: Any) -> None:
        if scope.get("type") != "http" or not self._is_heavy(scope):
            await self.app(scope, receive, send)
            return

        client = client_identifier(scope)
        if not self._limiter.allow(client, rate_limit_per_minute()):
            response = JSONResponse(
                {"detail": "Too many requests. Try again in a minute."},
                status_code=429,
                headers={"Retry-After": "60"},
            )
            await response(scope, receive, send)
            return

        if not self._gate.try_enter(max_concurrent_heavy_requests()):
            response = JSONResponse(
                {
                    "detail": (
                        "The server is busy with other video requests. "
                        "Try again shortly."
                    )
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
