"""Test isolation for the shared FastAPI app.

``RequestGuardMiddleware`` keeps its sliding window per client for the
lifetime of the app.  One pytest run issues more heavy requests from the
same ``testclient`` than the default minute budget, so without a reset the
later tests see a stale 429 that has nothing to do with what they assert.
"""

import pytest


@pytest.fixture(autouse=True)
def _reset_rate_limit_state() -> None:
    from processing_indexing.request_guard import reset_rate_limit_state

    reset_rate_limit_state()
    yield
    reset_rate_limit_state()
