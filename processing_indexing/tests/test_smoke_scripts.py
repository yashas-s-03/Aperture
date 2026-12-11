"""Unit tests for the hosted and container smoke scripts.

Both scripts are stdlib-only deployment tooling, so they are exercised
against stdlib fakes: a threaded ``http.server`` for the hosted checks and
monkeypatched module functions for the container wrapper.
"""

from __future__ import annotations

import importlib.util
import json
import socket
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Iterator

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SMOKE_HOSTED = REPO_ROOT / "scripts" / "smoke_hosted.py"
DOCKER_SMOKE = REPO_ROOT / "scripts" / "docker_smoke.py"
ALLOWED_ORIGIN = "http://test.example.com"
RANDOM_ORIGIN = "http://evil.example.com"


class FakeState:
    def __init__(self) -> None:
        self.failure = ""
        self.requests: list[tuple[str, str, dict[str, str], bytes]] = []


class _Server:
    def __init__(self, failure: str = "") -> None:
        self.state = FakeState()
        self.state.failure = failure
        state = self.state

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *args: Any) -> None:  # keep pytest output clean
                return

            def _read_body(self) -> bytes:
                length = int(self.headers.get("Content-Length") or 0)
                return self.rfile.read(length) if length else b""

            def _respond(
                self,
                status: int,
                payload: dict[str, Any] | None = None,
                headers: dict[str, str] | None = None,
            ) -> None:
                body = b"" if payload is None else json.dumps(payload).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                for key, value in (headers or {}).items():
                    self.send_header(key, value)
                self.end_headers()
                if body:
                    self.wfile.write(body)

            def _security_headers(self) -> dict[str, str]:
                if state.failure == "security":
                    return {}
                return {
                    "X-Content-Type-Options": "nosniff",
                    "X-Frame-Options": "DENY",
                    "Referrer-Policy": "no-referrer",
                }

            def _handle(self, method: str) -> None:
                body = self._read_body()
                state.requests.append((method, self.path, dict(self.headers), body))
                path = self.path.split("?", 1)[0]
                headers = self._security_headers()
                rid = self.headers.get("X-Request-Id")
                if rid:
                    headers["X-Request-Id"] = (
                        "wrong-id" if state.failure == "request_id" else rid
                    )

                if method == "OPTIONS":
                    origin = self.headers.get("Origin")
                    if origin == ALLOWED_ORIGIN and state.failure != "cors_origin":
                        headers["Access-Control-Allow-Origin"] = ALLOWED_ORIGIN
                    elif origin == RANDOM_ORIGIN and state.failure == "cors_echo":
                        headers["Access-Control-Allow-Origin"] = RANDOM_ORIGIN
                    self._respond(200, {}, headers)
                    return

                if path == "/api/runtime/profiles":
                    status = 500 if state.failure == "profiles" else 200
                    self._respond(status, {}, headers)
                elif path == "/api/runtime/limits":
                    value = "not-a-number" if state.failure == "limits" else 60
                    self._respond(200, {"window_seconds": value, "enabled": True}, headers)
                elif path == "/health/ready":
                    self._respond(503 if state.failure == "ready" else 200, {}, headers)
                elif path == "/api/processing/jobs":
                    self._respond(200 if state.failure == "console" else 404, {}, headers)
                elif path == "/openapi.json":
                    self._respond(200 if state.failure == "docs" else 404, {}, headers)
                elif path == "/api/runtime/metrics":
                    self._respond(200 if state.failure == "metrics" else 404, {}, headers)
                elif path == "/api/quick/library/videos":
                    if state.failure == "library":
                        self._respond(200, {}, headers)
                    else:
                        code = "wrong_code" if state.failure == "library_code" else "library_id_required"
                        self._respond(400, {"detail": "x", "code": code}, headers)
                elif path == "/api/quick/search":
                    if state.failure == "quick":
                        self._respond(200, {}, headers)
                    else:
                        code = "wrong_code" if state.failure == "quick_code" else "api_key_required"
                        self._respond(400, {"detail": "x", "code": code}, headers)
                else:
                    self._respond(404, {}, headers)

            def do_GET(self) -> None:  # noqa: N802 - http.server API
                self._handle("GET")

            def do_POST(self) -> None:  # noqa: N802 - http.server API
                self._handle("POST")

            def do_OPTIONS(self) -> None:  # noqa: N802 - http.server API
                self._handle("OPTIONS")

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    def __enter__(self) -> "_Server":
        self.thread.start()
        return self

    def __exit__(self, *exc: Any) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)

    @property
    def url(self) -> str:
        host, port = self.server.server_address[:2]
        return f"http://{host}:{port}"


def run_smoke(*flags: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SMOKE_HOSTED), *flags],
        capture_output=True,
        text=True,
        timeout=120,
    )


def test_smoke_hosted_passes_against_a_healthy_server() -> None:
    with _Server() as server:
        proc = run_smoke("--base-url", server.url, "--origin", ALLOWED_ORIGIN)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "FAIL" not in proc.stdout
    assert "PASS" in proc.stdout


@pytest.mark.parametrize(
    "failure, needle",
    [
        ("profiles", "GET /api/runtime/profiles 200"),
        ("limits", "limits body numbers/booleans only"),
        ("ready", "GET /health/ready 200"),
        ("console", "GET /api/processing/jobs 404 (console off)"),
        ("docs", "GET /openapi.json 404 (docs off)"),
        ("metrics", "GET /api/runtime/metrics 404 (metrics off)"),
        ("security", "security header x-content-type-options"),
        ("request_id", "X-Request-Id echoed"),
        ("cors_origin", "CORS preflight allows --origin"),
        ("cors_echo", "CORS does not echo random origin"),
        ("library", "GET /api/quick/library/videos no library id -> 400"),
        ("library_code", "library_id_required code"),
        ("quick", "POST /api/quick/search no key -> 400"),
        ("quick_code", "api_key_required code"),
    ],
)
def test_smoke_hosted_reports_each_failure(failure: str, needle: str) -> None:
    with _Server(failure) as server:
        proc = run_smoke("--base-url", server.url, "--origin", ALLOWED_ORIGIN)
    assert proc.returncode == 1
    failing = [line for line in proc.stdout.splitlines() if "FAIL" in line]
    assert any(needle in line for line in failing), proc.stdout


@pytest.mark.parametrize(
    "flag,path",
    [
        ("--expect-console", "/api/processing/jobs"),
        ("--expect-docs", "/openapi.json"),
        ("--expect-metrics", "/api/runtime/metrics"),
    ],
)
def test_smoke_hosted_accepts_on_flags(flag: str, path: str) -> None:
    with _Server() as server:
        proc = run_smoke(
            "--base-url", server.url, "--origin", ALLOWED_ORIGIN, flag, "on"
        )
    assert proc.returncode == 0, proc.stdout
    assert "skipping 404 check" in proc.stdout


def test_smoke_hosted_server_key_on_skips_the_keyless_post() -> None:
    with _Server("quick") as server:
        proc = run_smoke(
            "--base-url",
            server.url,
            "--origin",
            ALLOWED_ORIGIN,
            "--expect-server-key",
            "on",
        )
    assert proc.returncode == 0, proc.stdout
    assert "skipping 400 api_key_required" in proc.stdout


def test_smoke_hosted_never_sends_a_provider_key() -> None:
    with _Server() as server:
        proc = run_smoke("--base-url", server.url, "--origin", ALLOWED_ORIGIN)
        requests = list(server.state.requests)
    assert proc.returncode == 0, proc.stdout
    assert requests
    for method, path, headers, body in requests:
        blob = json.dumps(headers) + " " + body.decode("utf-8", "replace")
        assert "AIza" not in blob
        assert "api_key" not in blob.lower()
        assert "x-goog-api-key" not in blob.lower()
        assert "authorization" not in blob.lower()
    # The only POST is the deliberate keyless quick-search probe.
    assert [r for r in requests if r[0] == "POST"]


# ---------------------------------------------------------------------------
# docker_smoke.py pure parts
# ---------------------------------------------------------------------------


def _load_docker_smoke():
    spec = importlib.util.spec_from_file_location("docker_smoke", DOCKER_SMOKE)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


@pytest.fixture()
def docker_smoke(monkeypatch) -> Iterator[Any]:
    module = _load_docker_smoke()
    yield module


def _fake_run(monkeypatch, module, *, returncode: int = 0, stdout: str = ""):
    calls: list[list[str]] = []

    def fake(cmd, **kwargs):
        calls.append(list(cmd))
        return subprocess.CompletedProcess(cmd, returncode, stdout, "")

    monkeypatch.setattr(module, "run", fake)
    return calls


def test_wait_for_health_polls_the_published_port(docker_smoke):
    """Docker's ``.State.Health`` is absent on Podman; poll HTTP instead."""
    with _Server() as server:
        port = server.server.server_address[1]
        assert docker_smoke.wait_for_health("podman", "unused", port, timeout=5)


def test_wait_for_health_times_out_when_nothing_listens(docker_smoke):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    assert not docker_smoke.wait_for_health("podman", "unused", port, timeout=1)


def test_run_smoke_hosted_uses_the_container_origin(docker_smoke, monkeypatch):
    """The CORS preflight must use the origin the container was started with."""
    calls = _fake_run(monkeypatch, docker_smoke)
    ok, _ = docker_smoke.run_smoke_hosted("http://127.0.0.1:1234")
    assert ok
    command = calls[-1]
    assert "--origin" in command
    assert command[command.index("--origin") + 1] == docker_smoke.TEST_ORIGIN


def test_container_and_smoke_share_one_origin(docker_smoke, monkeypatch):
    monkeypatch.setattr(docker_smoke, "TEST_ORIGIN", "http://shared.example")
    calls = _fake_run(monkeypatch, docker_smoke, stdout="cid123")
    ok, _, _ = docker_smoke.run_container("podman", "tag")
    assert ok
    assert f"ALLOWED_ORIGINS={docker_smoke.TEST_ORIGIN}" in calls[-1]
    docker_smoke.run_smoke_hosted("http://127.0.0.1:1234")
    command = calls[-1]
    assert command[command.index("--origin") + 1] == docker_smoke.TEST_ORIGIN


def test_detect_engine_prefers_the_requested_engine(docker_smoke, monkeypatch):
    monkeypatch.setattr(
        docker_smoke.shutil, "which", lambda name: f"/usr/bin/{name}"
    )
    assert docker_smoke.detect_engine("docker") == "docker"
    assert docker_smoke.detect_engine("podman") == "podman"


def test_detect_engine_returns_none_when_nothing_is_installed(docker_smoke, monkeypatch):
    monkeypatch.setattr(docker_smoke.shutil, "which", lambda name: None)
    assert docker_smoke.detect_engine("docker") is None


def test_engine_defaults_to_docker(docker_smoke, monkeypatch):
    seen: list[Any] = []

    def fake_detect(preferred=None):
        seen.append(preferred)
        return None

    monkeypatch.setattr(docker_smoke, "detect_engine", fake_detect)
    monkeypatch.setattr(sys, "argv", ["docker_smoke.py"])
    assert docker_smoke.main() == 0
    assert seen == ["docker"]


def test_engine_flag_is_forwarded(docker_smoke, monkeypatch):
    seen: list[Any] = []
    monkeypatch.setattr(
        docker_smoke, "detect_engine", lambda preferred=None: seen.append(preferred) or None
    )
    monkeypatch.setattr(sys, "argv", ["docker_smoke.py", "--engine", "podman"])
    assert docker_smoke.main() == 0
    assert seen == ["podman"]


def test_unknown_engine_is_rejected_by_argparse(docker_smoke, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["docker_smoke.py", "--engine", "containerd"])
    with pytest.raises(SystemExit) as excinfo:
        docker_smoke.main()
    assert excinfo.value.code == 2


def test_print_table_marks_pass_and_fail(docker_smoke, capsys):
    docker_smoke.print_table([("ok", True, ""), ("bad", False, "why")])
    output = capsys.readouterr().out
    assert "PASS" in output and "FAIL" in output and "why" in output


def test_main_returns_zero_when_every_step_passes(docker_smoke, monkeypatch):
    _fake_run(monkeypatch, docker_smoke)
    monkeypatch.setattr(docker_smoke, "detect_engine", lambda preferred=None: "podman")
    monkeypatch.setattr(docker_smoke, "build_image", lambda engine, tag: (True, "built"))
    monkeypatch.setattr(
        docker_smoke, "run_container", lambda engine, tag: (True, "cid123", 12345)
    )
    monkeypatch.setattr(docker_smoke, "wait_for_health", lambda *a, **k: True)
    monkeypatch.setattr(docker_smoke, "run_smoke_hosted", lambda url: (True, "all pass"))
    monkeypatch.setattr(
        docker_smoke, "assert_container_only", lambda engine, cid: [("not root", True, "uid=1000")]
    )
    cleaned: list[str] = []
    monkeypatch.setattr(
        docker_smoke, "cleanup", lambda engine, cid: cleaned.append(cid or "")
    )
    monkeypatch.setattr(sys, "argv", ["docker_smoke.py"])

    assert docker_smoke.main() == 0
    assert cleaned == ["cid123"]


def test_main_returns_nonzero_when_a_container_check_fails(docker_smoke, monkeypatch):
    _fake_run(monkeypatch, docker_smoke)
    monkeypatch.setattr(docker_smoke, "detect_engine", lambda preferred=None: "podman")
    monkeypatch.setattr(docker_smoke, "build_image", lambda engine, tag: (True, "built"))
    monkeypatch.setattr(
        docker_smoke, "run_container", lambda engine, tag: (True, "cid123", 12345)
    )
    monkeypatch.setattr(docker_smoke, "wait_for_health", lambda *a, **k: True)
    monkeypatch.setattr(docker_smoke, "run_smoke_hosted", lambda url: (True, "all pass"))
    monkeypatch.setattr(
        docker_smoke,
        "assert_container_only",
        lambda engine, cid: [("torch not importable", False, "torch available")],
    )
    monkeypatch.setattr(docker_smoke, "cleanup", lambda engine, cid: None)
    monkeypatch.setattr(sys, "argv", ["docker_smoke.py"])

    assert docker_smoke.main() == 1


def test_container_is_removed_when_a_step_raises(docker_smoke, monkeypatch):
    _fake_run(monkeypatch, docker_smoke)
    monkeypatch.setattr(docker_smoke, "detect_engine", lambda preferred=None: "podman")
    monkeypatch.setattr(docker_smoke, "build_image", lambda engine, tag: (True, "built"))
    monkeypatch.setattr(
        docker_smoke, "run_container", lambda engine, tag: (True, "cid123", 12345)
    )
    monkeypatch.setattr(docker_smoke, "wait_for_health", lambda *a, **k: True)

    def boom(url):
        raise RuntimeError("smoke script exploded")

    monkeypatch.setattr(docker_smoke, "run_smoke_hosted", boom)
    cleaned: list[str] = []
    monkeypatch.setattr(
        docker_smoke, "cleanup", lambda engine, cid: cleaned.append(cid or "")
    )
    monkeypatch.setattr(sys, "argv", ["docker_smoke.py"])

    with pytest.raises(RuntimeError):
        docker_smoke.main()
    assert cleaned == ["cid123"]


def test_container_is_removed_when_smoke_fails(docker_smoke, monkeypatch):
    _fake_run(monkeypatch, docker_smoke)
    monkeypatch.setattr(docker_smoke, "detect_engine", lambda preferred=None: "podman")
    monkeypatch.setattr(docker_smoke, "build_image", lambda engine, tag: (True, "built"))
    monkeypatch.setattr(
        docker_smoke, "run_container", lambda engine, tag: (True, "cid123", 12345)
    )
    monkeypatch.setattr(docker_smoke, "wait_for_health", lambda *a, **k: True)
    monkeypatch.setattr(docker_smoke, "run_smoke_hosted", lambda url: (False, "FAIL"))
    cleaned: list[str] = []
    monkeypatch.setattr(
        docker_smoke, "cleanup", lambda engine, cid: cleaned.append(cid or "")
    )
    monkeypatch.setattr(sys, "argv", ["docker_smoke.py"])

    assert docker_smoke.main() == 1
    assert cleaned == ["cid123"]


def test_build_failure_stops_before_running(docker_smoke, monkeypatch):
    _fake_run(monkeypatch, docker_smoke)
    monkeypatch.setattr(docker_smoke, "detect_engine", lambda preferred=None: "podman")
    monkeypatch.setattr(docker_smoke, "build_image", lambda engine, tag: (False, "boom"))
    called: list[str] = []
    monkeypatch.setattr(
        docker_smoke, "run_container", lambda engine, tag: called.append("run")
    )
    monkeypatch.setattr(sys, "argv", ["docker_smoke.py"])

    assert docker_smoke.main() == 1
    assert called == []
