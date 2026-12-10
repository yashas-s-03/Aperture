"""Stable provider failure codes with curated, user-actionable messages.

Provider SDKs raise text that can contain account names, request ids and even
key fragments.  That text must never reach an API response or a log line.  This
module maps a categorised runtime error onto one of four stable codes and a
fixed English sentence, and exposes the same code for Drive's per-file failure
list.

Keep the codes in sync with ``video_search_frontend/src/lib/errorMapper.ts``.
"""

from __future__ import annotations

import logging

from fastapi import HTTPException

from .gemini_runtime import (
    GeminiAuthenticationError,
    GeminiQuotaError,
    GeminiRuntimeError,
    GeminiTransportError,
    redact_text,
)
from .observability import current_request_id
from .openai_runtime import OpenAIRuntimeError

PROVIDER_AUTH_FAILED = "provider_auth_failed"
PROVIDER_QUOTA_EXCEEDED = "provider_quota_exceeded"
PROVIDER_UNAVAILABLE = "provider_unavailable"
PROVIDER_ERROR = "provider_error"

# Curated messages: actionable, provider-agnostic, and free of raw SDK text.
PROVIDER_ERROR_MESSAGES: dict[str, str] = {
    PROVIDER_AUTH_FAILED: (
        "The model provider rejected the API key. Check the key on the Developer page."
    ),
    PROVIDER_QUOTA_EXCEEDED: (
        "The model provider quota or rate limit was reached. Wait a moment and "
        "try again, or check your provider plan."
    ),
    PROVIDER_UNAVAILABLE: (
        "The model provider could not be reached. Try again in a moment."
    ),
    PROVIDER_ERROR: (
        "The model provider returned an unexpected response. Try again."
    ),
}


def provider_error_code(exc: BaseException) -> str:
    """Classify a provider failure without inspecting its raw message."""

    if isinstance(exc, GeminiAuthenticationError):
        return PROVIDER_AUTH_FAILED
    if isinstance(exc, GeminiQuotaError):
        return PROVIDER_QUOTA_EXCEEDED
    if isinstance(exc, GeminiTransportError):
        return PROVIDER_UNAVAILABLE
    if isinstance(exc, OpenAIRuntimeError):
        if getattr(exc, "unavailable", False):
            return PROVIDER_UNAVAILABLE
        status = getattr(exc, "status", None)
        if status in {401, 403}:
            return PROVIDER_AUTH_FAILED
        if status == 429:
            return PROVIDER_QUOTA_EXCEEDED
        if isinstance(status, int) and status >= 500:
            return PROVIDER_UNAVAILABLE
        # An auth/key message can arrive without a status on the SDK path.
        text = str(exc).lower()
        if any(word in text for word in ("api key", "unauthorized", "forbidden")):
            return PROVIDER_AUTH_FAILED
        if any(word in text for word in ("quota", "rate limit", "too many requests")):
            return PROVIDER_QUOTA_EXCEEDED
        return PROVIDER_ERROR
    if isinstance(exc, GeminiRuntimeError):
        return PROVIDER_ERROR
    return PROVIDER_ERROR


def provider_error_detail(exc: BaseException) -> str:
    return PROVIDER_ERROR_MESSAGES[provider_error_code(exc)]


class ProviderError(HTTPException):
    """HTTPException carrying a stable provider code and curated detail.

    The status stays 502, matching the pre-existing behaviour, so the change is
    additive: clients keep receiving the same status while gaining ``code``.
    """

    def __init__(
        self,
        exc: BaseException,
        *,
        code: str | None = None,
        detail: str | None = None,
    ):
        self.code = code or provider_error_code(exc)
        super().__init__(
            status_code=502,
            detail=detail or PROVIDER_ERROR_MESSAGES[self.code],
        )


def log_provider_failure(
    logger: logging.Logger, operation: str, exc: BaseException
) -> None:
    """Log a redacted provider failure plus the request id. Never the raw text."""

    logger.warning(
        "%s failed: %s request_id=%s",
        operation,
        redact_text(exc),
        current_request_id() or "-",
    )
