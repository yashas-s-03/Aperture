"""Dispatch mode for handlers that never await.

An async handler runs on the event-loop thread. A long synchronous body (the
Drive indexer downloads and runs model calls) would therefore block every other
request for its whole duration. Sync handlers are dispatched to a worker thread
by Starlette, which is the correct mode for these functions.
"""
import inspect

from processing_indexing import debug_api, drive_library
from query_retrieval import api as query_api


def test_drive_indexer_runs_off_the_event_loop():
    assert not inspect.iscoroutinefunction(drive_library.index_drive_folder)


def test_processing_exception_handlers_are_synchronous():
    assert not inspect.iscoroutinefunction(debug_api.safe_request_validation_error)
    assert not inspect.iscoroutinefunction(debug_api.friendly_upload_parse_error)


def test_query_exception_handler_is_synchronous():
    assert not inspect.iscoroutinefunction(query_api.safe_request_validation_error)
