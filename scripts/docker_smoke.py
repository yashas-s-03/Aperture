"""Container image smoke test (stdlib only; runs on Windows/Linux/macOS).

Builds the API image, runs it with no keys on a free port
(with ALLOWED_ORIGINS set to a test origin), waits for the container to
report healthy (with a timeout), runs scripts/smoke_hosted.py against it,
then asserts container-only facts via `engine exec` (not root, torch not
importable, ENABLE_CONSOLE_ROUTES=false).  Always removes the container
(try/finally), prints a PASS/FAIL table, and exits non-zero on failure.

Unit-test the pure parts (argument parsing, result table, exit code) with
fakes.  If neither Docker nor Podman is available, say it was not run.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from typing import Any

# One origin for both the container's allowlist and the CORS preflight check.
TEST_ORIGIN = "http://127.0.0.1:9999"


def run(cmd: list[str], **kwargs: Any) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, **kwargs)


def detect_engine(preferred: str | None = None) -> str | None:
    """Return the first available container engine, or None.

    Order: the requested engine, then the other one.  The CLI default is
    ``docker`` so the documented workflow keeps working; Podman-only hosts
    can pass ``--engine podman`` or fall back automatically.
    """
    candidates: list[str] = []
    if preferred:
        candidates.append(preferred)
        candidates += [name for name in ("docker", "podman") if name != preferred]
    else:
        candidates = ["docker", "podman"]
    for engine in candidates:
        if shutil.which(engine):
            return engine
    return None


def engine_cmd(engine: str, *args: str) -> list[str]:
    return [engine, *args]


def build_image(engine: str, tag: str = "aperture:smoke") -> tuple[bool, str]:
    """Build the container image. Returns (ok, output)."""
    result = run(engine_cmd(engine, "build", "-t", tag, "."))
    return result.returncode == 0, result.stdout + result.stderr


def run_container(engine: str, tag: str = "aperture:smoke") -> tuple[bool, str, str | None]:
    """Run the image with no keys on a free port.

    Returns (ok, container_id_or_none, output_or_port).
    """
    # Find a free port
    import socket

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        port = s.getsockname()[1]

    env = dict(os.environ)
    env["ALLOWED_ORIGINS"] = TEST_ORIGIN
    env["PORT"] = str(port)

    result = run(
        engine_cmd(
            engine, "run", "-d", "-p", f"127.0.0.1:{port}:{port}",
            "-e", f"ALLOWED_ORIGINS={TEST_ORIGIN}",
            "-e", f"PORT={port}", tag,
        ),
        env=env,
    )
    if result.returncode != 0:
        return False, None, result.stdout + result.stderr

    cid = result.stdout.strip()
    return True, cid, port


def wait_for_health(engine: str, cid: str, port: int, timeout: int = 90) -> bool:
    """Wait for the container to answer its published readiness endpoint.

    Poll ``http://127.0.0.1:<port>/health/ready`` instead of reading
    ``.State.Health.Status``: Podman does not populate that field for images
    built with ``--format docker``, and an HTTP 200 is the fact that actually
    matters (the app is serving and Qdrant, if configured, is reachable).
    """
    url = f"http://127.0.0.1:{port}/health/ready"
    start = time.time()
    while time.time() - start < timeout:
        try:
            with urllib.request.urlopen(url, timeout=2) as response:
                if response.status == 200:
                    return True
        except OSError:
            pass
        time.sleep(1)
    return False


def run_smoke_hosted(base_url: str) -> tuple[bool, str]:
    """Run scripts/smoke_hosted.py against the running container."""
    result = run(
        [
            "python",
            "scripts/smoke_hosted.py",
            "--base-url", base_url,
            "--origin", TEST_ORIGIN,
        ]
    )
    return result.returncode == 0, result.stdout + result.stderr


def assert_container_only(engine: str, cid: str) -> list[tuple[str, bool, str]]:
    """Assert container-only facts via `engine exec`."""
    checks: list[tuple[str, bool, str]] = []

    # Not root
    result = run(engine_cmd(engine, "exec", cid, "id", "-u"))
    uid = result.stdout.strip()
    ok = uid != "0"
    checks.append(("not root", ok, f"uid={uid}"))

    # torch not importable
    result = run(
        engine_cmd(engine, "exec", cid, "python", "-c", "import torch; print('torch available')")
    )
    ok = result.returncode != 0
    checks.append(("torch not importable", ok, result.stdout.strip() + result.stderr.strip()))

    # ENABLE_CONSOLE_ROUTES=false
    result = run(
        engine_cmd(engine, "exec", cid, "sh", "-c", "echo $ENABLE_CONSOLE_ROUTES")
    )
    ok = result.stdout.strip() == "false"
    checks.append(("ENABLE_CONSOLE_ROUTES=false", ok, result.stdout.strip()))

    return checks


def cleanup(engine: str, cid: str | None) -> None:
    """Always remove the container."""
    if cid:
        run(engine_cmd(engine, "rm", "-f", cid))


def print_table(rows: list[tuple[str, bool, str]]) -> None:
    """Print a PASS/FAIL table."""
    width = max(len(r[0]) for r in rows) if rows else 0
    print("\nDocker smoke test results:")
    print("-" * (width + 20))
    for name, ok, detail in rows:
        status = "PASS" if ok else "FAIL"
        print(f"  {status:6} | {name:<{width}} | {detail}")
    print("-" * (width + 20))


def main() -> int:
    parser = argparse.ArgumentParser(description="Container image smoke test")
    parser.add_argument(
        "--tag", default="aperture:smoke", help="Container image tag to test"
    )
    parser.add_argument(
        "--engine", choices=["docker", "podman"], default="docker",
        help="Container engine to use (default: docker, falls back when absent)",
    )
    args = parser.parse_args()

    engine = detect_engine(args.engine)
    if engine is None:
        print("No container engine (docker or podman) available; skipping container smoke test.")
        return 0

    print(f"Using container engine: {engine}")

    rows: list[tuple[str, bool, str]] = []

    # Build image
    ok, output = build_image(engine, args.tag)
    rows.append(("build image", ok, output.strip()[:80]))
    if not ok:
        print_table(rows)
        return 1

    # Run container
    ok, cid, extra = run_container(engine, args.tag)
    rows.append(("run container", ok, cid or str(extra).strip()[:80]))
    if not ok:
        print_table(rows)
        return 1
    port = int(extra)

    try:
        # Wait for health
        ok = wait_for_health(engine, cid, port)  # type: ignore[arg-type]
        rows.append(("healthcheck", ok, "container became healthy"))
        if not ok:
            # Get logs for debugging
            log_result = run(engine_cmd(engine, "logs", cid))
            rows.append(("healthcheck logs", False, log_result.stdout + log_result.stderr))
            print_table(rows)
            return 1

        base_url = f"http://127.0.0.1:{port}"

        # Run smoke_hosted.py
        ok, output = run_smoke_hosted(base_url)
        rows.append(("smoke_hosted checks", ok, output.strip()[-80:]))
        if not ok:
            print_table(rows)
            return 1

        # Container-only assertions
        container_checks = assert_container_only(engine, cid)
        all_ok = True
        for name, ok, detail in container_checks:
            rows.append((name, ok, detail))
            if not ok:
                all_ok = False

        print_table(rows)
        return 0 if all_ok else 1
    finally:
        cleanup(engine, cid)


if __name__ == "__main__":
    sys.exit(main())
