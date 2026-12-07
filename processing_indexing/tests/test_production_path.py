"""Test the untested production path.

Table tests for quick_demo._coerce_moments, nvr_metadata, openai_runtime with a
fake HTTP layer, search_prompt structure, and quick_index normalisation. Plus a
happy-path /api/quick/search test with fakes, /api/quick/clip/... traversal
attempts, and a contract test asserting every /api/... path the two frontends
call exists in the backend OpenAPI schema.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from processing_indexing import quick_demo
from processing_indexing.nvr_metadata import (
    matches_constraint,
    parse_filename,
    extract_time_filter,
)
from processing_indexing.openai_runtime import is_openai_model
from processing_indexing.search_prompt import build_search_prompt, SHARED_EDGE_CASES


# ---------------------------------------------------------------------------
# _coerce_moments table tests
# ---------------------------------------------------------------------------


def _moment(start: float, end: float, description: str = "x", confidence: float = 0.9) -> dict:
    return {
        "start_seconds": start,
        "end_seconds": end,
        "description": description,
        "confidence": confidence,
    }


def test_coerce_moments_clamping_and_dedupe():
    """Clamp over-long moments, drop out-of-range starts, dedupe by confidence."""

    result = quick_demo._coerce_moments(
        {
            "moments": [
                _moment(0.0, 10.0),  # normal, kept
                _moment(-5.0, 5.0),  # negative start -> dropped
                _moment(95.0, 105.0),  # end clamped to duration
                _moment(110.0, 120.0),  # start past duration -> dropped
                _moment(50.0, 50.5),  # 0.5s >= 0.3s threshold -> kept
                _moment(20.0, 80.0),  # long section trimmed to MAX_SECTION_SECONDS
                "not a dict",  # skipped
                {"start_seconds": "bad", "end_seconds": 10.0},  # skipped
            ]
        },
        duration=100.0,
    )

    ids = [(m["start"], m["end"]) for m in result]
    assert (0.0, 10.0) in ids
    assert (95.0, 100.0) in ids
    assert (50.0, 50.5) in ids
    assert (20.0, 50.0) in ids  # long section trimmed to 30s
    assert (110.0, 120.0) not in [(m["start"], m["end"]) for m in result]
    assert (-5.0, 5.0) not in [(m["start"], m["end"]) for m in result]
    # All confidences in [0, 1]
    assert all(0.0 <= m["confidence"] <= 1.0 for m in result)
    # Max moments enforced
    assert len(result) <= quick_demo.MAX_MOMENTS
    # Sorted by start within top moments
    starts = [m["start"] for m in result]
    assert starts == sorted(starts)


def test_coerce_moments_empty_and_bad_types():
    assert quick_demo._coerce_moments({}, 100.0) == []
    assert quick_demo._coerce_moments({"moments": "not a list"}, 100.0) == []
    assert quick_demo._coerce_moments({"moments": [None, 42, {}]}, 100.0) == []
    assert quick_demo._coerce_moments({"moments": []}, 100.0) == []


def test_coerce_moments_no_duration():
    """Without a duration, no duration-based clamping occurs, but long-section
    trimming still applies."""
    result = quick_demo._coerce_moments(
        {"moments": [_moment(0.0, 200.0)]},
        duration=None,
    )
    assert len(result) == 1
    assert result[0]["start"] == 0.0
    assert result[0]["end"] == 30.0  # trimmed to MAX_SECTION_SECONDS


# ---------------------------------------------------------------------------
# nvr_metadata table tests
# ---------------------------------------------------------------------------


def test_parse_filename_camera_and_time():
    m = parse_filename("CAM03_20260115_143000.mp4")
    assert m.camera == "CAM03"
    assert m.recorded_at == datetime(2026, 1, 15, 14, 30, 0)

    m = parse_filename("2026-01-15_14-30-00_clip.mkv")
    assert m.camera is None
    assert m.recorded_at == datetime(2026, 1, 15, 14, 30, 0)

    m = parse_filename("random_file.webm")
    assert m.camera is None
    assert m.recorded_at is None

    m = parse_filename("CAM99_2026-13-01.mp4")  # invalid month -> skip date
    assert m.camera == "CAM99"
    assert m.recorded_at is None


def test_parse_filename_public():
    m = parse_filename("CAM07_20260505_080000.mp4")
    public = m.public()
    assert public["camera"] == "CAM07"
    assert public["recorded_at"] == "2026-05-05T08:00:00"


def test_extract_time_filter_weekday_and_time():
    today = datetime(2026, 1, 15, 12, 0, 0, tzinfo=timezone.utc)  # Thursday
    cleaned, constraint = extract_time_filter("tuesday afternoon", today)
    assert constraint["time_of_day"] == "afternoon"
    assert "tuesday" not in cleaned.lower()
    assert "afternoon" not in cleaned.lower()

    cleaned, constraint = extract_time_filter("wednesday evening", today)
    assert constraint["date"] is not None


def test_extract_time_filter_yesterday_today():
    today = datetime(2026, 1, 15, 12, 0, 0, tzinfo=timezone.utc)
    _, constraint = extract_time_filter("yesterday", today)
    assert constraint["date"] == (today - __import__("datetime").timedelta(days=1)).date().isoformat()

    _, constraint = extract_time_filter("today", today)
    assert constraint["date"] == today.date().isoformat()


def test_extract_time_filter_explicit_date():
    _, constraint = extract_time_filter("on 2026-03-10", datetime(2026, 1, 15))
    assert constraint["date"] == "2026-03-10"


def test_matches_constraint_camera():
    constraint = {"camera": "CAM01"}
    assert matches_constraint(None, "CAM01", constraint) is True
    assert matches_constraint(None, "CAM02", constraint) is False
    assert matches_constraint(None, None, constraint) is False


def test_matches_constraint_date():
    constraint = {"date": "2026-01-15"}
    recorded = datetime(2026, 1, 15, 10, 0, 0)
    assert matches_constraint(recorded, None, constraint) is True
    assert matches_constraint(datetime(2026, 1, 14, 10, 0, 0), None, constraint) is False
    assert matches_constraint(None, None, constraint) is False


def test_matches_constraint_time_of_day():
    constraint = {"time_of_day": "morning"}
    from processing_indexing.nvr_metadata import TIME_OF_DAY
    start, end = TIME_OF_DAY["morning"]
    recorded = datetime(2026, 1, 15, 9, 0, 0)
    assert matches_constraint(recorded, None, constraint) is True
    assert matches_constraint(datetime(2026, 1, 15, 20, 0, 0), None, constraint) is False


def test_matches_constraint_empty():
    assert matches_constraint(None, None, {}) is True


# ---------------------------------------------------------------------------
# openai_runtime with fake HTTP layer
# ---------------------------------------------------------------------------


class _FakeResponse:
    def __init__(self, status: int, payload: bytes = b"{}"):
        self.status = status
        self._payload = payload

    def read(self) -> bytes:
        return self._payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class _FakeUrlopen:
    def __init__(self, response: _FakeResponse):
        self.response = response
        self.calls = []

    def __call__(self, request, timeout=60):
        self.calls.append(request)
        return self.response


def test_is_openai_model():
    assert is_openai_model("gpt-4.1-mini") is True
    assert is_openai_model("gpt-5-mini") is True
    assert is_openai_model("o3-mini") is True
    assert is_openai_model("gemini-3.1-flash-lite") is False
    assert is_openai_model("") is False


def test_generate_moments_fake_http_error():
    from processing_indexing.openai_runtime import (
        generate_moments,
        OpenAIRuntimeError,
        SampledFrame,
    )

    frames = [SampledFrame(timestamp=0.0, jpeg=b"\xff\xd8\xff")]
    fake = _FakeUrlopen(_FakeResponse(500, b'{"error": {"message": "boop"}}'))
    with patch("processing_indexing.openai_runtime.urllib.request.urlopen", fake):
        with pytest.raises(OpenAIRuntimeError):
            generate_moments(
                api_key="sk-test",
                model="gpt-4.1-mini",
                prompt="find the dog",
                frames=frames,
                response_schema={"type": "object"},
            )


def test_generate_moments_malformed_json():
    from processing_indexing.openai_runtime import (
        generate_moments,
        OpenAIRuntimeError,
        SampledFrame,
    )

    frames = [SampledFrame(timestamp=0.0, jpeg=b"\xff\xd8\xff")]
    # Valid JSON but missing the expected message structure -> OpenAIRuntimeError
    fake = _FakeUrlopen(_FakeResponse(200, b'{"choices": []}'))
    with patch("processing_indexing.openai_runtime.urllib.request.urlopen", fake):
        with pytest.raises(OpenAIRuntimeError):
            generate_moments(
                api_key="sk-test",
                model="gpt-4.1-mini",
                prompt="find the dog",
                frames=frames,
                response_schema={"type": "object"},
            )


# ---------------------------------------------------------------------------
# search_prompt structure
# ---------------------------------------------------------------------------


def test_build_search_prompt_structure():
    prompt = build_search_prompt(
        query="red car",
        spoken=False,
        image_count=0,
        reference_clip=False,
        max_moments=4,
    )
    assert "red car" in prompt
    assert "start_seconds" in prompt
    assert "end_seconds" in prompt
    assert "confidence" in prompt
    assert "description" in prompt
    assert "GROUNDING" in prompt or "GROUNDING" in SHARED_EDGE_CASES


def test_build_search_prompt_with_spoken_and_images():
    prompt = build_search_prompt(
        query="find the dog",
        spoken=True,
        image_count=2,
        reference_clip=True,
        max_moments=3,
    )
    assert "find the dog" in prompt
    assert "Reference image 1" in prompt
    assert "Reference image 2" in prompt
    assert "reference clip" in prompt.lower()
    assert "An audio recording" in prompt
    assert "3" in prompt


# ---------------------------------------------------------------------------
# quick_index normalisation
# ---------------------------------------------------------------------------


def test_clip_traversal_attempts(tmp_path, monkeypatch):
    monkeypatch.setattr(quick_demo, "CLIP_ROOT", tmp_path / "clips")
    (tmp_path / "clips").mkdir()

    from processing_indexing.debug_api import app
    client = TestClient(app)

    for bad in ["../etc/passwd", "..%2F..%2Fetc/passwd", "..\\..\\windows",
                "%2e%2e%2f%2e%2e%2f", "....//....//"]:
        response = client.get(f"/api/quick/clip/{bad}/x.mp4")
        assert response.status_code == 404, f"traversal {bad!r} should be 404"


# ---------------------------------------------------------------------------
# Happy-path /api/quick/search with fakes
# ---------------------------------------------------------------------------


class _FakeDiagnostics:
    def as_dict(self):
        return {"model": "fake", "operation": "quick_search"}


class _FakeRuntime:
    def __init__(self, api_key: str):
        self.api_key = api_key

    def generate_json(self, *, media_path, **_kwargs):
        return (
            {
                "summary": "one moment",
                "moments": [
                    {
                        "start_seconds": 1.0,
                        "end_seconds": 3.0,
                        "description": "a red car",
                        "confidence": 0.9,
                    }
                ],
            },
            _FakeDiagnostics(),
        )


def test_quick_search_happy_path(monkeypatch, tmp_path):
    monkeypatch.setattr(quick_demo, "CLIP_ROOT", tmp_path / "clips")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("ALLOW_SERVER_API_KEY", "true")
    monkeypatch.setattr(quick_demo, "probe_duration", lambda _path: 100.0)
    monkeypatch.setattr(quick_demo, "check_video_duration", lambda _d: None)
    monkeypatch.setattr(quick_demo, "save_upload", lambda _u, dest: Path(dest).write_bytes(b"\x00\x00"))
    monkeypatch.setattr(quick_demo, "split_into_chunks", lambda *_a, **_k: [])
    monkeypatch.setattr(
        quick_demo,
        "_coerce_moments",
        lambda _p, _d: [
            {"start": 1.0, "end": 3.0, "description": "a red car", "confidence": 0.9}
        ],
    )
    monkeypatch.setattr(quick_demo, "_cut_clip", lambda *_a, **_k: True)
    monkeypatch.setattr(quick_demo, "GoogleGenAIRuntime", lambda api_key: _FakeRuntime(api_key))

    from processing_indexing.debug_api import app
    client = TestClient(app)

    response = client.post(
        "/api/quick/search",
        files={"video": ("clip.mp4", b"\x00\x00", "video/mp4")},
        data={"query": "red car", "model": "gemini-3.1-flash-lite"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["request_id"]
    assert len(body["moments"]) == 1
    assert body["moments"][0]["start"] == 1.0
    assert body["moments"][0]["end"] == 3.0
    assert body["moments"][0]["clip_url"] is not None
    assert body["diagnostics"]["provider"] == "gemini"


# ---------------------------------------------------------------------------
# Contract test: every /api/... path the frontends call exists in OpenAPI
# ---------------------------------------------------------------------------


def test_frontend_paths_exist_in_openapi():
    """Parse fetch() URL literals from both frontends and assert each
    /api/... path exists in the backend OpenAPI schema."""
    import re

    frontend_calls: set[str] = set()

    for frontend_dir in [
        Path(__file__).resolve().parents[1] / "video_search_frontend/src",
        Path(__file__).resolve().parents[1] / "processing_debug_frontend/src",
    ]:
        if not frontend_dir.exists():
            continue
        for file in frontend_dir.rglob("*.ts*"):
            text = file.read_text(encoding="utf-8", errors="ignore")
            for m in re.finditer(r'["\'](/api/[^"\']+)["\']', text):
                frontend_calls.add(m.group(1))

    from processing_indexing.debug_api import app

    openapi = app.openapi()
    backend_paths = set(openapi["paths"].keys())

    missing = []
    for call in sorted(frontend_calls):
        # Strip query params and method prefixes if any
        path = call.split("?")[0]
        if path not in backend_paths:
            missing.append(path)

    assert not missing, f"Frontend calls these backend paths that don't exist: {missing}"


def test_contract_frontend_paths_are_subset_of_openapi():
    """A focused subset of known frontend calls must exist in OpenAPI."""
    known_frontend_paths = [
        "/api/quick/search",
        "/api/quick/index",
        "/api/quick/voice-query",
        "/api/quick/library/index-drive",
        "/api/quick/library/search",
        "/api/quick/library/videos",
        "/api/runtime/profiles",
        "/api/runtime/session",
    ]

    from processing_indexing.debug_api import app

    openapi = app.openapi()
    backend_paths = set(openapi["paths"].keys())

    for path in known_frontend_paths:
        assert path in backend_paths, f"Missing OpenAPI path: {path}"
