"""SSE and job-control edge cases.

The API pipeline finishes with status ``completed`` while the local pipeline
uses the ``RunStatus`` spellings. The SSE endpoint must treat every one of
those as terminal or the browser reconnects forever after a successful job.
Unknown start/cancel ids must be a 404, not a 500 from an uncaught KeyError.
"""
import inspect

from fastapi.testclient import TestClient

from processing_indexing import debug_api
from processing_indexing.models import RunStatus


def test_every_pipeline_terminal_status_stops_the_stream():
    terminal = debug_api.TERMINAL_JOB_STATUSES
    assert {status.value for status in RunStatus} <= terminal
    # api-gemini jobs report "completed" (not the RunStatus spelling).
    assert "completed" in terminal


def test_events_handler_is_async_so_it_does_not_block_a_thread():
    assert inspect.iscoroutinefunction(debug_api.events)


def test_unknown_job_start_returns_404():
    client = TestClient(debug_api.app, raise_server_exceptions=False)
    response = client.post("/api/processing/jobs/does-not-exist/start")
    assert response.status_code == 404


def test_unknown_job_cancel_returns_404():
    client = TestClient(debug_api.app, raise_server_exceptions=False)
    response = client.post("/api/processing/jobs/does-not-exist/cancel")
    assert response.status_code == 404


def test_unknown_job_events_returns_404():
    client = TestClient(debug_api.app, raise_server_exceptions=False)
    response = client.get("/api/processing/jobs/does-not-exist/events")
    assert response.status_code == 404
