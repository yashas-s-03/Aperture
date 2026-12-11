"""Keep the CI workflow runnable from the requirements it installs.

The coverage step passes ``--cov`` to pytest, but ``pytest-cov`` is a plugin
that must be installed explicitly.  It was missing from
``requirements-processing.txt``, so the job failed with
``unrecognized arguments: --cov=...`` before running a single test.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "quality.yml"
REQUIREMENTS = ROOT / "requirements-processing.txt"


def test_coverage_flags_are_backed_by_the_pytest_cov_plugin() -> None:
    workflow = WORKFLOW.read_text(encoding="utf-8")
    requirements = REQUIREMENTS.read_text(encoding="utf-8")
    assert "--cov=" in workflow
    assert "pytest-cov" in requirements
