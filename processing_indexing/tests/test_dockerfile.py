"""The hosted image must start as the non-root user.

Round 4 C0: the first real image build failed at import time because
``JobManager`` creates ``/app/processing_jobs`` eagerly and the directory did
not exist for the unprivileged runtime user.  Guard the Dockerfile fix without
needing a container daemon in the unit-test job.
"""

from pathlib import Path

DOCKERFILE = Path(__file__).resolve().parents[2] / "Dockerfile"


def _dockerfile() -> str:
    return DOCKERFILE.read_text(encoding="utf-8")


def test_image_runs_as_non_root() -> None:
    assert "USER aperture" in _dockerfile()


def test_jobs_directory_is_created_for_the_runtime_user() -> None:
    text = _dockerfile()
    assert "mkdir -p /app/processing_jobs" in text
    assert "chown -R aperture:aperture /app/processing_jobs" in text


def test_healthcheck_probes_a_route_the_app_actually_serves() -> None:
    """The image serves ``/health/ready``; a bare ``/health`` is a 404."""
    assert "/health/ready" in _dockerfile()


def test_api_docs_are_disabled_in_the_hosted_image() -> None:
    """The app defaults docs to on; the hosted image must turn them off."""
    assert "ENABLE_API_DOCS=false" in _dockerfile()
