"""Event-loop safety.

Heavy quick-path handlers must be plain ``def`` so Starlette runs them off the
event loop; otherwise a blocking model call stalls every other request.
"""
from __future__ import annotations

import ast
import inspect
import threading
import time
from pathlib import Path

from fastapi.testclient import TestClient

from processing_indexing import quick_demo, quick_index

QUICK_SEARCH = quick_demo.quick_search
QUICK_VOICE = quick_demo.quick_voice_query
QUICK_INDEX = quick_index.quick_index

DENYLISTED = {
    "subprocess.run",
    "subprocess.Popen",
    "time.sleep",
    "urllib.request.urlopen",
    "shutil.copyfileobj",
    "ThreadPoolExecutor",
}


def _blocking_names_in(source: str) -> set[str]:
    found: set[str] = set()
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            name = None
            if isinstance(func, ast.Name):
                name = func.id
            elif isinstance(func, ast.Attribute):
                parts = []
                cur: ast.AST | None = func
                while isinstance(cur, ast.Attribute):
                    parts.append(cur.attr)
                    cur = cur.value
                if isinstance(cur, ast.Name):
                    parts.append(cur.id)
                    name = ".".join(reversed(parts))
            if name in DENYLISTED:
                found.add(name)
            if isinstance(func, ast.Attribute) and func.attr == "generate_json":
                found.add("<self>.generate_json()")
    return found


def test_quick_handlers_are_sync_def_not_async_def():
    assert not inspect.iscoroutinefunction(QUICK_SEARCH)
    assert not inspect.iscoroutinefunction(QUICK_VOICE)
    assert not inspect.iscoroutinefunction(QUICK_INDEX)


def test_no_async_route_handler_blocks_the_event_loop():
    """Every async def route/middleware in the two packages must not reach a
    denylisted blocking call directly in its own body."""
    packages = [quick_demo, quick_index]
    import processing_indexing.debug_api as debug_api
    import query_retrieval.api as query_api

    packages += [debug_api, query_api]

    bad: list[str] = []
    for pkg in packages:
        src_path = Path(pkg.__file__)
        src = src_path.read_text(encoding="utf-8")
        tree = ast.parse(src)

        for node in ast.walk(tree):
            if not isinstance(node, ast.AsyncFunctionDef):
                continue
            body = ast.get_source_segment(src, node) or ""
            blocking = _blocking_names_in(body)
            if blocking:
                bad.append(f"{src_path.name}:{node.name} -> {sorted(blocking)}")

    assert not bad, "async route handlers must not call blocking APIs:\n" + "\n".join(bad)


def _make_app_client(tmp_path, monkeypatch, block_event: threading.Event):
    monkeypatch.setattr(quick_demo, "CLIP_ROOT", tmp_path / "clips")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("ALLOW_SERVER_API_KEY", "true")
    monkeypatch.setattr(quick_demo, "probe_duration", lambda _path: 400.0)
    monkeypatch.setattr(quick_demo, "check_video_duration", lambda _d: None)
    monkeypatch.setattr(quick_demo, "save_upload", lambda _u, dest: Path(dest).write_bytes(b"\x00\x00"))
    monkeypatch.setattr(
        quick_demo,
        "split_into_chunks",
        lambda *_a, **_k: [
            quick_demo.Chunk(path=tmp_path / "chunk.mp4", offset_seconds=0.0, duration_seconds=120.0)
        ],
    )
    monkeypatch.setattr(quick_demo, "_coerce_moments", lambda _p, _d: [])
    monkeypatch.setattr(quick_demo, "_cut_clip", lambda *_a, **_k: True)

    class FakeRuntime:
        def __init__(self, api_key: str):
            self.api_key = api_key

        def generate_json(self, *, media_path, **_kwargs):
            # Block here: this is the call that used to stall the event loop.
            block_event.wait(timeout=10)
            return ({"summary": "x", "moments": []}, {})

    monkeypatch.setattr(quick_demo, "GoogleGenAIRuntime", FakeRuntime)

    from processing_indexing.debug_api import app

    return TestClient(app)


def test_blocked_heavy_route_does_not_stall_the_event_loop(tmp_path, monkeypatch):
    block_event = threading.Event()
    block_event.clear()
    client = _make_app_client(tmp_path, monkeypatch, block_event)

    # Dummy upload: quick_search re-reads the file; give it a real multipart file.
    video_bytes = b"\x00\x00" * 100
    result: dict = {}

    def run_heavy() -> None:
        response = client.post(
            "/api/quick/search",
            data={"query": "find the car", "language": "english"},
            files={"video": ("clip.mp4", video_bytes, "video/mp4")},
        )
        result["status"] = response.status_code

    thread = threading.Thread(target=run_heavy)
    thread.start()

    # While the heavy route is blocked inside generate_json, a light route must
    # still answer quickly (the event loop is free because quick_search is sync).
    deadline = time.time() + 5
    profiled = None
    while time.time() < deadline:
        profiled = client.get("/api/runtime/profiles")
        if profiled.status_code == 200:
            break
        time.sleep(0.05)

    assert profiled is not None and profiled.status_code == 200, (
        "event loop was stalled by the blocked heavy route"
    )

    block_event.set()
    thread.join(timeout=10)
    assert result.get("status") == 200
