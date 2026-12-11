"""Job uploads stream to disk and finished jobs are retained then evicted.

The upload handler used to buffer every upload in a BytesIO and copy it again
into JobManager, so a large request held roughly twice its size in RAM. Jobs
were also never pruned, so a long-running process accumulated job directories
forever.
"""
from __future__ import annotations

import io
import os
import time
from pathlib import Path

import pytest

from processing_indexing.debug_jobs import Job, JobManager
from processing_indexing.runtime_limits import (
    job_ttl_minutes,
    max_retained_jobs,
)


def _make_job(tmp_path, status: str, index: int, finished_at: float | None = None) -> Job:
    name = f"{index:032d}"
    directory = tmp_path / name
    directory.mkdir()
    path = directory / "video.mp4"
    path.write_bytes(b"\x00\x00" * 50)
    job = Job(name, directory, path, {}, {"duration": 10.0})
    job.status = status
    if finished_at is not None:
        job.finished_at = finished_at
    return job


def _fake_probe(path: Path):
    class _Meta:
        def model_dump(self):
            return {"duration": 10.0, "container": "mp4"}

    return _Meta()


def test_create_streams_to_disk_instead_of_buffering_in_ram(monkeypatch, tmp_path):
    monkeypatch.delenv("MAX_UPLOAD_MB", raising=False)
    monkeypatch.setattr(
        "processing_indexing.debug_jobs.probe_video", _fake_probe
    )
    monkeypatch.setattr(
        "processing_indexing.debug_jobs.stable_video_id", lambda _p: "fake-id"
    )
    manager = JobManager(tmp_path, runtime_config_resolver=lambda _sid: {})

    source = io.BytesIO(b"fake-video-bytes" * 10)
    job = manager.create("video.mp4", source, {})

    # The bytes landed on disk, not only in a buffer.
    assert job.video_path.is_file()
    assert job.video_path.read_bytes() == b"fake-video-bytes" * 10
    # The source stream was fully consumed.
    assert source.read() == b""


def test_create_enforces_upload_cap_and_removes_partial_directory(
    monkeypatch, tmp_path
):
    monkeypatch.setenv("MAX_UPLOAD_MB", "1")
    monkeypatch.setattr(
        "processing_indexing.debug_jobs.probe_video", _fake_probe
    )
    monkeypatch.setattr(
        "processing_indexing.debug_jobs.stable_video_id", lambda _p: "fake-id"
    )
    manager = JobManager(tmp_path, runtime_config_resolver=lambda _sid: {})

    source = io.BytesIO(b"\x00" * (2 * 1024 * 1024))  # 2 MB > 1 MB cap
    from processing_indexing.upload_guard import UploadTooLargeError

    with pytest.raises(UploadTooLargeError):
        manager.create("video.mp4", source, {})

    # The partial job directory must not be left behind.
    assert not any(tmp_path.iterdir()), "partial job directory was not removed"


def test_retained_jobs_evict_the_oldest_terminal_jobs_first(monkeypatch, tmp_path):
    monkeypatch.setenv("MAX_RETAINED_JOBS", "2")
    manager = JobManager(tmp_path, runtime_config_resolver=lambda _sid: {})

    now = time.time()
    jobs = []
    for index in range(4):
        job = _make_job(tmp_path, "completed", index, finished_at=now - index * 100)
        os.utime(job.directory, (job.finished_at, job.finished_at))
        manager.jobs[job.id] = job
        jobs.append(job)

    manager._evict_retained_jobs()

    survivors = {j.id for j in manager.jobs.values()}
    assert jobs[0].id in survivors and jobs[1].id in survivors
    assert jobs[2].id not in survivors and jobs[3].id not in survivors
    assert not jobs[2].directory.exists()
    assert not jobs[3].directory.exists()


def test_active_jobs_are_never_evicted(monkeypatch, tmp_path):
    monkeypatch.setenv("MAX_RETAINED_JOBS", "1")
    manager = JobManager(tmp_path, runtime_config_resolver=lambda _sid: {})

    active = _make_job(tmp_path, "running", 0)
    old_terminal = _make_job(
        tmp_path, "completed", 1, finished_at=time.time() - 500
    )
    new_terminal = _make_job(
        tmp_path, "completed", 2, finished_at=time.time() - 100
    )
    manager.jobs[active.id] = active
    manager.jobs[old_terminal.id] = old_terminal
    manager.jobs[new_terminal.id] = new_terminal

    manager._evict_retained_jobs()

    ids = {j.id for j in manager.jobs.values()}
    assert active.id in ids
    assert new_terminal.id in ids
    assert old_terminal.id not in ids
    assert not old_terminal.directory.exists()


def test_events_capped_at_two_thousand_with_dropped_counter(monkeypatch, tmp_path):
    manager = JobManager(tmp_path, runtime_config_resolver=lambda _sid: {})
    job = _make_job(tmp_path, "created", 0)
    manager.jobs[job.id] = job

    for index in range(2500):
        manager._event(job, f"event-{index}")

    assert len(job.events) <= 2000
    assert job.dropped_events == 2500 - len(job.events)


def test_ttl_startup_sweep_removes_orphan_job_directories(monkeypatch, tmp_path):
    monkeypatch.setenv("JOB_TTL_MINUTES", "60")
    manager = JobManager(tmp_path, runtime_config_resolver=lambda _sid: {})

    active = _make_job(tmp_path, "running", 3)
    manager.jobs[active.id] = active

    # Orphan directories use job-id-shaped names (32 digits); active jobs are
    # tracked by the manager and never swept.
    old_dir = tmp_path / "00000000000000000000000000000001"
    old_dir.mkdir()
    (old_dir / "video.mp4").write_bytes(b"\x00\x00")
    old_mtime = time.time() - 70 * 60  # 70 minutes old
    os.utime(old_dir, (old_mtime, old_mtime))

    recent_dir = tmp_path / "00000000000000000000000000000002"
    recent_dir.mkdir()
    (recent_dir / "video.mp4").write_bytes(b"\x00\x00")

    assert old_dir.exists() and recent_dir.exists()

    manager._sweep_stale_job_directories()

    assert not old_dir.exists()
    assert recent_dir.exists()
    assert active.id in {j.id for j in manager.jobs.values()}


def test_env_accessors_have_documentable_defaults():
    assert job_ttl_minutes() == 0
    assert max_retained_jobs() == 0
