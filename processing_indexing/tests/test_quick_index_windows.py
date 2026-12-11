"""Window normalisation shared by both indexing entry points.

The single-file helper and the ``/index`` route used to carry byte-identical
copies of this block.  These tests pin the behaviour before the extraction so
the two paths cannot drift.
"""

from __future__ import annotations

import math

from processing_indexing.quick_index import _build_windows


def _payload(*windows: object) -> dict[str, object]:
    return {"windows": list(windows), "summary": " summary "}


def test_sorts_by_start_and_clamps_to_duration() -> None:
    payload = _payload(
        {"start_seconds": 20, "end_seconds": 30, "caption": " late "},
        {
            "start_seconds": 0,
            "end_seconds": 10,
            "transcript": " hi ",
            "objects": [" car ", "  "],
        },
    )

    windows = _build_windows(payload, "abc123def", 25.0)

    assert [window["start"] for window in windows] == [0, 20]
    assert windows[1]["end"] == 25.0
    assert windows[0]["window_id"] == "abc123de_w001"
    assert windows[1]["window_id"] == "abc123de_w000"
    assert windows[0]["caption"] == ""
    assert windows[0]["transcript"] == "hi"
    assert windows[0]["objects"] == ["car"]


def test_drops_every_invalid_entry() -> None:
    payload = _payload(
        "not a dict",
        {"start_seconds": "x", "end_seconds": 1},
        {"start_seconds": 0, "end_seconds": math.inf},
        {"start_seconds": -1, "end_seconds": 4},
        {"start_seconds": 4, "end_seconds": 4},
        {"start_seconds": 10, "end_seconds": 20},
        {"start_seconds": 1, "end_seconds": 2, "caption": "kept"},
    )

    windows = _build_windows(payload, "req", 10.0)

    assert [window["caption"] for window in windows] == ["kept"]


def test_non_list_payload_yields_no_windows() -> None:
    assert _build_windows({"windows": "nope"}, "req", 10.0) == []
    assert _build_windows({}, "req", 10.0) == []


def test_vectors_are_deterministic_placeholders() -> None:
    payload = _payload({"start_seconds": 0, "end_seconds": 5, "caption": "c"})

    first = _build_windows(payload, "req", 5.0)[0]
    second = _build_windows(payload, "req", 5.0)[0]

    assert first["vectors"] == second["vectors"]
    assert first["vectors"]["visual"] == {
        "dimensions": 512,
        "preview": first["vectors"]["visual"]["preview"],
        "checksum": first["vectors"]["visual"]["checksum"],
        "placeholder": True,
    }
    assert set(first["vectors"]) == {"visual", "audio_event", "speech_text", "vlm_text"}
    assert first["vectors"]["speech_text"]["dimensions"] == 1024
