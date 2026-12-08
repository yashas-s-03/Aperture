"""Operator-tunable runtime limits, read from the environment at call time.

These are functions rather than import-time constants so a test can override
one limit without reloading modules, and so a deployed process can be tuned
through environment variables without a code change. Invalid or missing values
fall back to the documented default rather than failing the request path.
"""
from __future__ import annotations

import logging
import os

_MEGABYTE = 1024 * 1024


def _int_env(name: str, default: int, *, minimum: int = 0) -> int:
    raw = os.environ.get(name, "").strip()
    if not raw:
        return default
    try:
        value = int(raw)
    except ValueError:
        return default
    if value < minimum:
        return default
    return value


def _bool_env(name: str, default: bool = False) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def max_upload_bytes() -> int:
    """Largest accepted upload/download. ``MAX_UPLOAD_MB`` (default 700)."""

    return _int_env("MAX_UPLOAD_MB", 700, minimum=1) * _MEGABYTE


def max_upload_megabytes() -> int:
    return max_upload_bytes() // _MEGABYTE


def clip_ttl_minutes() -> int:
    """How long generated quick-search clips stay on disk. Default 60."""

    return _int_env("CLIP_TTL_MINUTES", 60, minimum=1)


def max_video_seconds() -> float:
    """Longest accepted video duration. ``MAX_VIDEO_MINUTES`` (default 120)."""

    return float(_int_env("MAX_VIDEO_MINUTES", 120, minimum=1) * 60)


def allow_server_api_key() -> bool:
    """Whether a server-configured provider key may be used for a request.

    Off by default: an operator who deploys a shared key must opt in, so a
    public instance does not silently spend the owner's quota.
    """

    return _bool_env("ALLOW_SERVER_API_KEY", False)


def rate_limit_per_minute() -> int:
    """Per-client request budget. ``30`` per minute for heavy routes; ``0`` disables it."""

    return _int_env("RATE_LIMIT_PER_MINUTE", 30)


def max_concurrent_heavy_requests() -> int:
    """How many media-heavy requests may run at once. Default 2."""

    return _int_env("MAX_CONCURRENT_HEAVY_REQUESTS", 2, minimum=1)


def trust_proxy_headers() -> bool:
    """Whether ``X-Forwarded-For`` may identify the client for rate limits."""

    return _bool_env("TRUST_PROXY_HEADERS", False)


def runtime_session_cap() -> int:
    """Maximum live in-memory runtime sessions. Default 200."""

    return _int_env("RUNTIME_SESSION_CAP", 200, minimum=1)


def api_index_concurrency() -> int:
    """Window-level indexing concurrency. Default 1 (serial)."""

    return _int_env("API_INDEX_CONCURRENCY", 1, minimum=1)


def job_ttl_minutes() -> int:
    """Finished jobs older than this are swept. ``0`` (default) disables it."""

    return _int_env("JOB_TTL_MINUTES", 0)


def max_retained_jobs() -> int:
    """Maximum finished jobs kept in memory; oldest evicted first. ``0`` disables it."""

    return _int_env("MAX_RETAINED_JOBS", 0)


def allow_shared_library() -> bool:
    """Whether a missing ``X-Library-Id`` falls back to the shared default library.

    Off by default: every Drive request must carry a per-browser library id, so
    one visitor cannot read or clear another's indexed videos.
    """

    return _bool_env("ALLOW_SHARED_LIBRARY", False)


def server_key_daily_requests() -> int:
    """Requests served with the server key per UTC day. ``0`` = unlimited."""

    return _int_env("SERVER_KEY_DAILY_REQUESTS", 0)


def server_key_daily_video_minutes() -> int:
    """Video minutes processed with the server key per UTC day. ``0`` = unlimited."""

    return _int_env("SERVER_KEY_DAILY_VIDEO_MINUTES", 0)


def enable_console_routes() -> bool:
    """Whether the console/dev routes (/api/processing/*, /api/index/*,
    /api/query/*, /api/test-assets) are registered.

    The hosted image serves only the Vite app, so it sets this to ``false``.
    Local dev keeps it ``true`` (the default). The quick/product routes
    (/api/quick/*, /api/runtime/*) are always available.
    """

    return _bool_env("ENABLE_CONSOLE_ROUTES", True)


def log_level() -> str:
    """Root log level name. Default ``INFO``."""

    value = os.environ.get("LOG_LEVEL", "INFO").strip().upper()
    return value or "INFO"


def configure_logging() -> None:
    """Apply ``LOG_LEVEL`` to the root logger.

    Module-level loggers inherit this level. An unknown name degrades to INFO
    rather than raising during process start.
    """

    level = getattr(logging, log_level(), logging.INFO)
    logging.getLogger().setLevel(level if isinstance(level, int) else logging.INFO)


# --- Shared CORS allowlist -------------------------------------------------

_LOCAL_ORIGINS = (
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3001",
    "http://localhost:3017",
    "http://127.0.0.1:3017",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
)


def cors_allowed_origins() -> list[str]:
    """CORS allowlist shared by the processing API and the query API.

    Local development origins plus any origins from ALLOWED_ORIGINS.
    """

    extra = [
        origin.strip()
        for origin in os.environ.get("ALLOWED_ORIGINS", "").split(",")
        if origin.strip()
    ]
    return list(_LOCAL_ORIGINS) + extra


def cors_allow_origin_regex() -> str:
    """Regex matching Vercel preview deploy subdomains."""

    return os.environ.get("ALLOWED_ORIGIN_REGEX", r"https://.*\.vercel\.app")


def log_client_ip() -> bool:
    """Whether client IPs appear in access logs. Off by default for privacy."""

    return _bool_env("LOG_CLIENT_IP", False)


def enable_metrics() -> bool:
    """Whether in-memory request counters are exposed at /api/runtime/metrics."""

    return _bool_env("ENABLE_METRICS", False)


def trusted_proxy_hops() -> int:
    """How many proxy hops to trust when parsing ``X-Forwarded-For``.

    Only used when ``TRUST_PROXY_HEADERS`` is enabled.  Counts from the right
    (closest to this server) so a chain of trusted proxies is stripped before
    reading the client address.
    """

    return _int_env("TRUSTED_PROXY_HOPS", 1, minimum=1)


def enable_api_docs() -> bool:
    """Whether API docs (OpenAPI, /docs, /redoc) are exposed.

    The Docker image sets this to ``false`` so the hosted image serves only
    the Vite app without OpenAPI endpoints.
    """

    return _bool_env("ENABLE_API_DOCS", True)
