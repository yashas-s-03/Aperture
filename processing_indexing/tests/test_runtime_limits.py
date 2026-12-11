"""Tests for operator-tunable runtime limits.

Defaults are part of the deployment contract; an invalid value must fall back
to the default rather than crash a request.
"""
import pytest

from processing_indexing import runtime_limits


def test_documented_defaults(monkeypatch):
    for name in (
        "MAX_UPLOAD_MB",
        "CLIP_TTL_MINUTES",
        "MAX_VIDEO_MINUTES",
        "ALLOW_SERVER_API_KEY",
        "RATE_LIMIT_PER_MINUTE",
        "MAX_CONCURRENT_HEAVY_REQUESTS",
        "TRUST_PROXY_HEADERS",
        "RUNTIME_SESSION_CAP",
        "API_INDEX_CONCURRENCY",
        "LOG_LEVEL",
    ):
        monkeypatch.delenv(name, raising=False)

    assert runtime_limits.max_upload_bytes() == 700 * 1024 * 1024
    assert runtime_limits.clip_ttl_minutes() == 60
    assert runtime_limits.max_video_seconds() == 120 * 60
    assert runtime_limits.allow_server_api_key() is False
    assert runtime_limits.rate_limit_per_minute() == 30
    assert runtime_limits.max_concurrent_heavy_requests() == 2
    assert runtime_limits.trust_proxy_headers() is False
    assert runtime_limits.runtime_session_cap() == 200
    assert runtime_limits.api_index_concurrency() == 1
    assert runtime_limits.log_level() == "INFO"


def test_values_are_read_from_the_environment(monkeypatch):
    monkeypatch.setenv("MAX_UPLOAD_MB", "5")
    monkeypatch.setenv("CLIP_TTL_MINUTES", "15")
    monkeypatch.setenv("MAX_VIDEO_MINUTES", "3")
    monkeypatch.setenv("ALLOW_SERVER_API_KEY", "true")
    monkeypatch.setenv("RATE_LIMIT_PER_MINUTE", "30")
    monkeypatch.setenv("MAX_CONCURRENT_HEAVY_REQUESTS", "4")
    monkeypatch.setenv("TRUST_PROXY_HEADERS", "yes")
    monkeypatch.setenv("RUNTIME_SESSION_CAP", "10")
    monkeypatch.setenv("API_INDEX_CONCURRENCY", "3")
    monkeypatch.setenv("LOG_LEVEL", "debug")

    assert runtime_limits.max_upload_bytes() == 5 * 1024 * 1024
    assert runtime_limits.clip_ttl_minutes() == 15
    assert runtime_limits.max_video_seconds() == 180
    assert runtime_limits.allow_server_api_key() is True
    assert runtime_limits.rate_limit_per_minute() == 30
    assert runtime_limits.max_concurrent_heavy_requests() == 4
    assert runtime_limits.trust_proxy_headers() is True
    assert runtime_limits.runtime_session_cap() == 10
    assert runtime_limits.api_index_concurrency() == 3
    assert runtime_limits.log_level() == "DEBUG"


@pytest.mark.parametrize("raw", ["", "not-a-number", "-4"])
def test_invalid_or_nonpositive_values_fall_back_safely(monkeypatch, raw):
    monkeypatch.setenv("MAX_UPLOAD_MB", raw)
    assert runtime_limits.max_upload_bytes() == 700 * 1024 * 1024
