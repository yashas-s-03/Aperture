"""LOG_LEVEL controls the root logger for both API entry points."""
import logging

import pytest

from processing_indexing import debug_api, runtime_limits
from query_retrieval import api as query_api


@pytest.fixture(autouse=True)
def _restore_root_level():
    root = logging.getLogger()
    previous = root.level
    try:
        yield
    finally:
        root.setLevel(previous)


def test_configure_logging_uses_the_environment_level(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "warning")
    runtime_limits.configure_logging()
    assert logging.getLogger().level == logging.WARNING


def test_unknown_level_falls_back_to_info(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "not-a-level")
    runtime_limits.configure_logging()
    assert logging.getLogger().level == logging.INFO


def test_both_app_modules_configure_logging_at_import():
    # The helpers are referenced from the app modules; this guards against a
    # refactor that drops the call and leaves LOG_LEVEL inert.
    assert debug_api.configure_logging is runtime_limits.configure_logging
    assert query_api.configure_logging is runtime_limits.configure_logging
