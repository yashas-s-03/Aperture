"""Docker image smoke test (stdlib only; runs on Windows/Linux/macOS).

Builds the API image, runs it with no keys on a free port
(with ALLOWED_ORIGINS set to a test origin), waits for the container to
report healthy (with a timeout), runs scripts/smoke_hosted.py against it,
then asserts container-only facts via `docker exec` (not root, torch not
importable, ENABLE_CONSOLE_ROUTES=false).  Always removes the container
(try/finally), prints a PASS/FAIL table, and exits non-zero on failure.

Unit-test the pure parts (argument parsing, result table, exit code) with
fakes.  If Docker is unavailable here, say it was not run.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from typing import Any


def run(cmd: list[str], **kwargs: Any) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, **kwargs)


def build_image(tag: str = "aperture:smoke") -> tuple[bool, str]:
    """Build the Docker image. Returns (ok, output)."""
    result = run(["docker", "build", "-t", tag, "."])
    return result.returncode == 0, result.stdout + result.stderr


def run_container(tag: str = "aperture:smoke") -> tuple[bool, str, str | None]:
    """Run the image with no keys on a free port.

    Returns (ok, container_id_or_none, output)."""
    # Find a free port
    import socket

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        port = s.getsockname()[1]

    env = dict(os.environ)
    env["ALLOWED_ORIGINS"] = "http://127.0.0.1:9999"
    env["PORT"] = str(port)

    result = run(
        [
            "docker",
            "run",
            "-d",
            "-p",
            f"127.0.0.1:{port}:{port}",
            "-e",
            f"ALLOWED_ORIGINS=http://127.0.0.1:9999",
            "-e",
            f"PORT={port}",
            tag,
        ]
    )
    if result.returncode != 0:
        return False, None, result.stdout + result.stderr

    cid = result.stdout.strip()
    return True, cid, port


def wait_for_health(cid: str, port: int, timeout: int = 30) -> bool:
    """Wait for the container healthcheck to become healthy."""
    start = time.time()
    while time.time() - start < timeout:
        result = run(
            ["docker", "inspect", "--format", "{{.State.Health.Status}}", cid]
        )
        if result.returncode == 0 and result.stdout.strip() == "healthy":
            return True
        time.sleep(1)
    return False


def run_smoke_hosted(base_url: str) -> tuple[bool, str]:
    """Run scripts/smoke_hosted.py against the running container."""
    result = run(["python", "scripts/smoke_hosted.py", "--base-url", base_url])
    return result.returncode == 0, result.stdout + result.stderr


def assert_container_only(cid: str) -> list[tuple[str, bool, str]]:
    """Assert container-only facts via docker exec."""
    checks: list[tuple[str, bool, str]] = []

    # Not root
    result = run(["docker", "exec", cid, "id", "-u"])
    uid = result.stdout.strip()
    ok = uid != "0"
    checks.append(("not root", ok, f"uid={uid}"))

    # torch not importable
    result = run(
        ["docker", "exec", cid, "python", "-c", "import torch; print('torch available')"]
    )
    ok = result.returncode != 0
    checks.append(("torch not importable", ok, result.stdout.strip() + result.stderr.strip()))

    # ENABLE_CONSOLE_ROUTES=false
    result = run(
        ["docker", "exec", cid, "sh", "-c", "echo $ENABLE_CONSOLE_ROUTES"]
    )
    ok = result.stdout.strip() == "false"
    checks.append(("ENABLE_CONSOLE_ROUTES=false", ok, result.stdout.strip()))

    return checks


def cleanup(cid: str | None) -> None:
    """Always remove the container."""
    if cid:
        run(["docker", "rm", "-f", cid])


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
    parser = argparse.ArgumentParser(description="Docker image smoke test")
    parser.add_argument(
        "--tag", default="aperture:smoke", help="Docker image tag to test"
    )
    args = parser.parse_args()

    rows: list[tuple[str, bool, str]] = []

    # Build image
    ok, output = build_image(args.tag)
    rows.append(("build image", ok, output.strip()[:80]))
    if not ok:
        print_table(rows)
        return 1

    # Run container
    ok, cid, port = run_container(args.tag)
    rows.append(("run container", ok, cid or output.strip()[:80]))
    if not ok:
        print_table(rows)
        return 1

    try:
        # Wait for health
        ok = wait_for_health(cid, port)  # type: ignore[arg-type]
        rows.append(("healthcheck", ok, "container became healthy"))
        if not ok:
            # Get logs for debugging
            log_result = run(["docker", "logs", cid])
            rows.append(("healthcheck logs", False, log_result.stdout + log_result.stderr))
            print_table(rows)
            cleanup(cid)
            return 1

        base_url = f"http://127.0.0.1:{port}"

        # Run smoke_hosted.py
        ok, output = run_smoke_hosted(base_url)
        rows.append(("smoke_hosted checks", ok, output.strip()[-80:]))
        if not ok:
            print_table(rows)
            cleanup(cid)
            return 1

        # Container-only assertions
        container_checks = assert_container_only(cid)
        all_ok = True
        for name, ok, detail in container_checks:
            rows.append((name, ok, detail))
            if not ok:
                all_ok = False

        print_table(rows)
        return 0 if all_ok else 1
    finally:
        cleanup(cid)


if __name__ == "__main__":
    sys.exit(main())
