"""Regression tests for the safe Gemini runtime primitives.

Two failure modes are pinned here because both are invisible until a provider
misbehaves: an exception whose string form is empty must not crash the
redactor, and process-control exceptions must never be turned into a retryable
provider error.
"""
import pytest

from processing_indexing.gemini_runtime import (
    call_with_retry,
    classify_gemini_error,
    redact_text,
)


def test_redact_text_handles_exception_with_empty_message():
    # ``str(TimeoutError())`` is the empty string; indexing the first line
    # used to raise IndexError inside the failure path itself.
    assert redact_text(TimeoutError()) == ""


def test_redact_text_still_hides_credentials():
    assert "AIza" not in redact_text("request failed: AIzaSyFAKEKEY1234567890")
    assert "secret" not in redact_text("Bearer secret-token-value").lower()


def test_classify_empty_message_exception_is_transport_error():
    classified = classify_gemini_error(TimeoutError())
    assert classified.error_type == "transport"
    assert classified.retryable is True


def test_call_with_retry_does_not_swallow_keyboard_interrupt():
    def operation() -> None:
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        call_with_retry(operation, model="gemini-3.1-flash-lite", operation_name="test")
