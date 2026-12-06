"""Per-UTC-day budget for requests served with the SERVER key.

When a deployment opts into spending its own provider key
(``ALLOW_SERVER_API_KEY=true``), anonymous traffic can drain the owner's quota.
This module bounds that spend in two independent ways:

* ``SERVER_KEY_DAILY_REQUESTS`` - maximum requests served with the server key
  per UTC day (0 = unlimited).
* ``SERVER_KEY_DAILY_VIDEO_MINUTES`` - maximum video minutes processed with the
  server key per UTC day (0 = unlimited).

Both limits are process-local and in-memory, matching the single-process
design. A clock is injected so tests can drive a fake day without waiting.

Over budget raises :class:`ServerKeyBudgetExhausted` (HTTP 429 with
``code: server_budget_exhausted``) before any model call.
"""

from __future__ import annotations

import threading
from datetime import datetime, timezone
from typing import Callable

from fastapi import HTTPException


class ServerKeyBudgetExhausted(HTTPException):
    """Raised when the server-key daily budget is exhausted."""

    def __init__(self, message: str = "Server key daily budget exhausted"):
        self.code = "server_budget_exhausted"
        super().__init__(status_code=429, detail=message)


class ServerKeyBudget:
    """Thread-safe per-UTC-day counter for server-key requests and minutes."""

    def __init__(self, clock: Callable[[], datetime] | None = None) -> None:
        self._clock = clock or (lambda: datetime.now(timezone.utc))
        self._lock = threading.Lock()
        self._day: str | None = None
        self._requests = 0
        self._minutes = 0.0

    def _rollover(self) -> None:
        day = self._clock().date().isoformat()
        if self._day != day:
            self._day = day
            self._requests = 0
            self._minutes = 0.0

    def check_request(self, limit: int) -> None:
        """Count one request served with the server key; raise if over budget."""

        if limit <= 0:
            return  # unlimited
        with self._lock:
            self._rollover()
            if self._requests >= limit:
                raise ServerKeyBudgetExhausted(
                    "Server key daily request budget exhausted"
                )
            self._requests += 1

    def charge_minutes(self, minutes: float, limit: int) -> None:
        """Charge processed video minutes; raise if over budget."""

        if limit <= 0 or minutes <= 0:
            return  # unlimited, or nothing to charge
        with self._lock:
            self._rollover()
            if self._minutes + minutes > limit:
                raise ServerKeyBudgetExhausted(
                    "Server key daily video-minute budget exhausted"
                )
            self._minutes += minutes

    def reset(self) -> None:
        """Clear all counters (tests only)."""

        with self._lock:
            self._day = None
            self._requests = 0
            self._minutes = 0.0

    @property
    def requests(self) -> int:
        with self._lock:
            self._rollover()
            return self._requests

    @property
    def minutes(self) -> float:
        with self._lock:
            self._rollover()
            return self._minutes


server_key_budget = ServerKeyBudget()


def check_server_key_request(limit: int) -> None:
    """Count one request served with the server key; raise if over budget."""

    server_key_budget.check_request(limit)


def charge_server_key_minutes(minutes: float, limit: int) -> None:
    """Charge processed video minutes; raise if over budget."""

    server_key_budget.charge_minutes(minutes, limit)


def reset_server_key_budget_for_tests() -> None:
    """Reset the module-level budget (tests only)."""

    server_key_budget.reset()
