"""Indexing-job concurrency is bounded by API_INDEX_CONCURRENCY.

The manager used to hard-code one active job. The cap is now configurable so a
larger host can opt in, while the default stays serial for predictable local
resource use.
"""
import pytest

from processing_indexing.debug_jobs import Job, JobManager


def _job(tmp_path, name: str) -> Job:
    directory = tmp_path / name
    directory.mkdir()
    path = directory / "video.mp4"
    path.write_bytes(b"x")
    return Job(name, directory, path, {}, {})


def _startable(tmp_path, name: str) -> Job:
    job = _job(tmp_path, name)
    job.status = "created"
    return job


def test_default_cap_allows_only_one_active_job(monkeypatch, tmp_path):
    monkeypatch.delenv("API_INDEX_CONCURRENCY", raising=False)
    manager = JobManager(tmp_path, runtime_config_resolver=lambda _sid: {})
    monkeypatch.setattr(manager, "_run", lambda _job: None)
    first = _startable(tmp_path, "first")
    second = _startable(tmp_path, "second")
    manager.jobs[first.id] = first
    manager.jobs[second.id] = second

    manager.start(first.id)
    with pytest.raises(RuntimeError):
        manager.start(second.id)


def test_higher_cap_allows_more_active_jobs(monkeypatch, tmp_path):
    monkeypatch.setenv("API_INDEX_CONCURRENCY", "2")
    manager = JobManager(tmp_path, runtime_config_resolver=lambda _sid: {})
    monkeypatch.setattr(manager, "_run", lambda _job: None)
    first = _startable(tmp_path, "first")
    second = _startable(tmp_path, "second")
    manager.jobs[first.id] = first
    manager.jobs[second.id] = second

    manager.start(first.id)
    manager.start(second.id)

    assert manager.active_count() == 2
