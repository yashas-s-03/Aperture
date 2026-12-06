"""Qdrant failure taxonomy for the per-modality search helper.

A 404 means the collection has not been created yet: an empty result is the
honest answer. Authentication failures and server errors mean the search did
not run, and must surface as QdrantSearchError so the API returns 503 instead
of an empty result set that looks like "no matches".
"""
import pytest
from qdrant_client.http.exceptions import UnexpectedResponse

from query_retrieval import qdrant_client as qdrant


class _FakeClient:
    def __init__(self, exc: Exception):
        self._exc = exc

    def query_points(self, **_kwargs):
        raise self._exc


def _unexpected(status: int) -> UnexpectedResponse:
    return UnexpectedResponse(
        status_code=status, reason_phrase="test", content=b"", headers={}
    )


def _patch_client(monkeypatch, status: int) -> None:
    monkeypatch.setattr(
        qdrant, "connect_qdrant", lambda: _FakeClient(_unexpected(status))
    )


def test_missing_collection_404_is_an_empty_result(monkeypatch):
    _patch_client(monkeypatch, 404)
    assert qdrant._search("visual", [0.0], 5) == []


@pytest.mark.parametrize("status", [401, 403, 429, 500, 503])
def test_auth_and_server_errors_are_not_swallowed(monkeypatch, status):
    _patch_client(monkeypatch, status)
    with pytest.raises(qdrant.QdrantSearchError):
        qdrant._search("visual", [0.0], 5)
