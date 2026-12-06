"""Server-key daily budget.

Requests and video minutes served with the server key are counted per UTC day
and raise ``ServerKeyBudgetExhausted`` (HTTP 429,
``code: server_budget_exhausted``) once a configured cap is exceeded.
"""
from __future__ import annotations

from datetime import datetime, timezone

import pytest

from processing_indexing.server_key_budget import (
    ServerKeyBudgetExhausted,
    charge_server_key_minutes,
    check_server_key_request,
    reset_server_key_budget_for_tests,
    server_key_budget,
)


def _fixed_clock(moment: datetime):
    return lambda: moment


def test_check_request_counts_up_to_the_limit_then_raises():
    reset_server_key_budget_for_tests()
    server_key_budget._clock = _fixed_clock(datetime(2026, 12, 6, 10, 0, tzinfo=timezone.utc))
    check_server_key_request(2)
    check_server_key_request(2)  # second request still within limit of 2
    with pytest.raises(ServerKeyBudgetExhausted) as caught:
        check_server_key_request(2)  # third request exceeds the limit
    assert caught.value.code == "server_budget_exhausted"
    assert caught.value.status_code == 429


def test_check_request_is_unlimited_when_limit_is_zero():
    reset_server_key_budget_for_tests()
    server_key_budget._clock = _fixed_clock(datetime(2026, 12, 6, 10, 0, tzinfo=timezone.utc))
    for _ in range(100):
        check_server_key_request(0)  # 0 means unlimited


def test_charge_minutes_counts_up_to_the_limit_then_raises():
    reset_server_key_budget_for_tests()
    server_key_budget._clock = _fixed_clock(datetime(2026, 12, 6, 10, 0, tzinfo=timezone.utc))
    charge_server_key_minutes(6.0, 10)
    charge_server_key_minutes(4.0, 10)  # total 10, still within the limit
    with pytest.raises(ServerKeyBudgetExhausted):
        charge_server_key_minutes(1.0, 10)  # 11 > 10


def test_charge_minutes_is_unlimited_when_limit_is_zero():
    reset_server_key_budget_for_tests()
    server_key_budget._clock = _fixed_clock(datetime(2026, 12, 6, 10, 0, tzinfo=timezone.utc))
    for _ in range(100):
        charge_server_key_minutes(60.0, 0)  # 0 means unlimited


def test_counters_reset_at_utc_midnight():
    reset_server_key_budget_for_tests()
    clock = _fixed_clock(datetime(2026, 12, 5, 23, 50, tzinfo=timezone.utc))
    server_key_budget._clock = clock
    check_server_key_request(5)
    charge_server_key_minutes(30.0, 100)
    assert server_key_budget.requests == 1
    assert server_key_budget.minutes == 30.0

    # Advance past midnight: counters must reset.
    server_key_budget._clock = _fixed_clock(datetime(2026, 12, 6, 0, 5, tzinfo=timezone.utc))
    assert server_key_budget.requests == 0
    assert server_key_budget.minutes == 0.0


def test_budget_exhausted_has_the_stable_code():
    exc = ServerKeyBudgetExhausted("some reason")
    assert exc.code == "server_budget_exhausted"
    assert exc.status_code == 429
