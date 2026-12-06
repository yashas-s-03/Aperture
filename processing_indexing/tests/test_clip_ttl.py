"""Clip lifetime and the on-disk temporary namespace.

Clips are written under a process-wide temp directory and, before this change,
were only removed on process restart. An unattended deployment therefore grew
without bound. Each request now sweeps directories older than CLIP_TTL_MINUTES.
"""
import os
import time

from processing_indexing import quick_demo


def test_temp_namespace_is_project_specific():
    assert quick_demo._CLIP_ROOT.name == "aperture_quick"


def test_sweep_removes_only_expired_request_directories(monkeypatch, tmp_path):
    root = tmp_path / "aperture_quick"
    root.mkdir()
    old = root / "old_request"
    fresh = root / "fresh_request"
    old.mkdir()
    fresh.mkdir()
    (old / "clip_0.mp4").write_bytes(b"old")
    (fresh / "clip_0.mp4").write_bytes(b"fresh")

    stale = time.time() - 2 * 60 * 60
    os.utime(old, (stale, stale))
    monkeypatch.setattr(quick_demo, "_CLIP_ROOT", root)
    monkeypatch.setenv("CLIP_TTL_MINUTES", "60")

    removed = quick_demo.sweep_expired_clips()

    assert removed == 1
    assert not old.exists()
    assert fresh.exists()


def test_sweep_is_a_noop_when_the_root_does_not_exist(monkeypatch, tmp_path):
    monkeypatch.setattr(quick_demo, "_CLIP_ROOT", tmp_path / "missing")
    assert quick_demo.sweep_expired_clips() == 0
