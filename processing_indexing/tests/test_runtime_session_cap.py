"""The in-memory runtime-session store must be bounded.

Sessions hold provider credentials and are never persisted, but an open create
endpoint could otherwise grow the process without limit. The store evicts the
oldest session once RUNTIME_SESSION_CAP (default 200) is reached.
"""
import pytest

from processing_indexing.runtime_sessions import RuntimeSessionStore


def _create(store: RuntimeSessionStore):
    return store.create(profile_id="self-hosted-v1")


def test_store_evicts_the_oldest_session_at_the_cap():
    store = RuntimeSessionStore(max_sessions=2)

    first = _create(store)
    second = _create(store)
    third = _create(store)

    assert len(store) == 2
    with pytest.raises(Exception):
        store.get(first.id)
    assert store.get(second.id).id == second.id
    assert store.get(third.id).id == third.id


def test_store_reads_the_cap_from_the_environment(monkeypatch):
    monkeypatch.setenv("RUNTIME_SESSION_CAP", "1")
    store = RuntimeSessionStore()

    _create(store)
    _create(store)

    assert len(store) == 1
