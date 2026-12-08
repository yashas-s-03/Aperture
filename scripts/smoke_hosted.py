"""Smoke test for a hosted Aperture backend (stdlib only; urllib/http.client).

Usage:
    python scripts/smoke_hosted.py --base-url URL [options]

Each check prints PASS/FAIL with a one-line reason:

  * /api/runtime/profiles 200
  * /api/runtime/limits 200 with only numeric/boolean values
  * /health/ready 200
  * /api/processing/jobs 404 when --expect-console off
  * /openapi.json 404 when --expect-docs off
  * /api/runtime/metrics 404 when --expect-metrics off
  * security headers present
  * X-Request-Id echoed
  * CORS preflight allows --origin and does not echo a random origin
  * GET /api/quick/library/videos without X-Library-Id gives 400 library_id_required
  * with --expect-server-key off, POST /api/quick/search with a tiny dummy file
    and no key gives 400 api_key_required (skip when on: never spend)

Never sends a real key, never triggers a model call.

Can be unit-tested against a local fake server.
"""

from __future__ import annotations

import argparse
import http.client
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


def http_request(
    method: str,
    url: str,
    headers: dict[str, str] | None = None,
    body: bytes | None = None,
    timeout: float = 10.0,
) -> tuple[int, dict[str, str], bytes]:
    """Make an HTTP request and return (status, headers, body)."""
    req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body_data = resp.read()
            return resp.status, dict(resp.headers), body_data
    except urllib.error.HTTPError as e:
        body_data = e.read()
        return e.code, dict(e.headers), body_data
    except Exception as e:
        return 0, {}, str(e).encode()


def post_multipart(
    url: str,
    fields: dict[str, str],
    files: dict[str, tuple[str, bytes, str]] | None = None,
    timeout: float = 10.0,
) -> tuple[int, dict[str, str], bytes]:
    """Build a multipart/form-data POST request manually (no external deps)."""
    boundary = "----SmokeTestBoundary" + str(abs(hash(url)))
    parts: list[bytes] = []

    for name, value in fields.items():
        parts.append(f"--{boundary}".encode())
        parts.append(f'Content-Disposition: form-data; name="{name}"'.encode())
        parts.append(b"")
        parts.append(value.encode())
        parts.append(b"")

    if files:
        for name, (filename, data, content_type) in files.items():
            parts.append(f"--{boundary}".encode())
            parts.append(
                f'Content-Disposition: form-data; name="{name}"; filename="{filename}"'.encode()
            )
            parts.append(f"Content-Type: {content_type}".encode())
            parts.append(b"")
            parts.append(data)
            parts.append(b"")

    parts.append(f"--{boundary}--".encode())
    parts.append(b"")

    body = b"\r\n".join(parts)
    headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}
    return http_request("POST", url, headers=headers, body=body, timeout=timeout)


class SmokeResult:
    """Collect PASS/FAIL results."""

    def __init__(self) -> None:
        self.checks: list[tuple[str, bool, str]] = []

    def check(self, name: str, ok: bool, detail: str = "") -> None:
        self.checks.append((name, ok, detail))

    def all_passed(self) -> bool:
        return all(ok for _, ok, _ in self.checks)

    def print_table(self) -> None:
        width = max(len(name) for name, _, _ in self.checks) if self.checks else 0
        print("\nSmoke test results:")
        print("-" * (width + 20))
        for name, ok, detail in self.checks:
            status = "PASS" if ok else "FAIL"
            print(f"  {status:6} | {name:<{width}} | {detail}")
        print("-" * (width + 20))


def check_status_only(result: tuple[int, dict[str, str], bytes], expected: int) -> tuple[bool, str]:
    status, _, _ = result
    ok = status == expected
    return ok, f"status={status} expected={expected}"


def check_header_present(
    result: tuple[int, dict[str, str], bytes], header_name: str
) -> tuple[bool, str]:
    _, headers, _ = result
    # Header names are case-insensitive
    for k, v in headers.items():
        if k.lower() == header_name.lower():
            return True, f"{header_name}={v}"
    return False, f"missing header {header_name}"


def check_header_value(
    result: tuple[int, dict[str, str], bytes], header_name: str, expected_value: str
) -> tuple[bool, str]:
    _, headers, _ = result
    for k, v in headers.items():
        if k.lower() == header_name.lower() and v == expected_value:
            return True, f"{header_name}={v}"
    return False, f"expected {header_name}={expected_value}"


def check_json_body(result: tuple[int, dict[str, str], bytes]) -> tuple[bool, str]:
    _, _, body = result
    try:
        data = json.loads(body)
        return True, f"valid JSON ({len(body)} bytes)"
    except (json.JSONDecodeError, UnicodeDecodeError):
        return False, f"invalid JSON: {body[:100]}"


def check_only_numbers_booleans(result: tuple[int, dict[str, str], bytes]) -> tuple[bool, str]:
    """Check that JSON body contains only numbers and booleans."""
    _, _, body = result
    try:
        data = json.loads(body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return False, f"invalid JSON: {body[:100]}"

    if not isinstance(data, dict):
        return False, "top level is not an object"

    for k, v in data.items():
        if not isinstance(v, (bool, int, float)):
            return False, f"key {k} is not a number/boolean: {type(v).__name__}"
    return True, "all values are numbers/booleans"


def check_x_request_id_echoed(
    result: tuple[int, dict[str, str], bytes],
) -> tuple[bool, str]:
    """Check that X-Request-Id response header matches what we sent."""
    # This needs to be checked with a specific request id, so this is a helper
    return True, "n/a"


def main() -> int:
    parser = argparse.ArgumentParser(description="Smoke test a hosted Aperture backend")
    parser.add_argument("--base-url", required=True, help="Backend base URL")
    parser.add_argument("--origin", default="http://test.example.com", help="Origin for CORS preflight")
    parser.add_argument("--expect-server-key", choices=["on", "off"], default="off",
                        help="Whether server key is expected to be available")
    parser.add_argument("--expect-docs", choices=["on", "off"], default="off",
                        help="Whether OpenAPI docs are expected")
    parser.add_argument("--expect-console", choices=["on", "off"], default="off",
                        help="Whether console routes are expected")
    parser.add_argument("--expect-metrics", choices=["on", "off"], default="off",
                        help="Whether metrics endpoint is expected")
    args = parser.parse_args()

    results = SmokeResult()

    # Helper to run a check
    def check(name: str, ok: bool, detail: str = "") -> None:
        results.check(name, ok, detail)

    # 1. /api/runtime/profiles 200
    r = http_request("GET", f"{args.base_url}/api/runtime/profiles")
    ok, detail = check_status_only(r, 200)
    check("GET /api/runtime/profiles 200", ok, detail)

    # 2. /api/runtime/limits 200 with only numeric/boolean values
    r = http_request("GET", f"{args.base_url}/api/runtime/limits")
    ok, detail = check_status_only(r, 200)
    check("GET /api/runtime/limits 200", ok, detail)
    if ok:
        ok2, detail2 = check_only_numbers_booleans(r)
        check("limits body numbers/booleans only", ok2, detail2)

    # 3. /health/ready 200
    r = http_request("GET", f"{args.base_url}/health/ready")
    ok, detail = check_status_only(r, 200)
    check("GET /health/ready 200", ok, detail)

    # 4. Console routes off when --expect-console off
    if args.expect_console == "off":
        r = http_request("GET", f"{args.base_url}/api/processing/jobs")
        ok, detail = check_status_only(r, 404)
        check("GET /api/processing/jobs 404 (console off)", ok, detail)
    else:
        check("console routes on (skipping 404 check)", True, "not checked when --expect-console on")

    # 5. /openapi.json 404 when --expect-docs off
    if args.expect_docs == "off":
        r = http_request("GET", f"{args.base_url}/openapi.json")
        ok, detail = check_status_only(r, 404)
        check("GET /openapi.json 404 (docs off)", ok, detail)
    else:
        check("docs on (skipping 404 check)", True, "not checked when --expect-docs on")

    # 6. /api/runtime/metrics 404 when --expect-metrics off
    if args.expect_metrics == "off":
        r = http_request("GET", f"{args.base_url}/api/runtime/metrics")
        ok, detail = check_status_only(r, 404)
        check("GET /api/runtime/metrics 404 (metrics off)", ok, detail)
    else:
        check("metrics on (skipping 404 check)", True, "not checked when --expect-metrics on")

    # 7. Security headers present
    r = http_request("GET", f"{args.base_url}/api/runtime/profiles")
    security_headers = ["x-content-type-options", "x-frame-options", "referrer-policy"]
    all_sec_ok = True
    for h in security_headers:
        ok, detail = check_header_present(r, h)
        check(f"security header {h}", ok, detail)
        if not ok:
            all_sec_ok = False

    # 8. X-Request-Id echoed
    rid = "smoke-test-request-12345"
    r = http_request("GET", f"{args.base_url}/api/runtime/profiles", {"X-Request-Id": rid})
    ok, detail = check_header_value(r, "x-request-id", rid)
    check("X-Request-Id echoed", ok, detail)

    # 9. CORS preflight allows --origin and does not echo random origin
    preflight = http_request(
        "OPTIONS",
        f"{args.base_url}/api/quick/search",
        {
            "Origin": args.origin,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type,x-library-id",
        },
    )
    ok, detail = check_header_value(preflight, "access-control-allow-origin", args.origin)
    check("CORS preflight allows --origin", ok, detail)

    # Random origin should not be echoed
    random_origin = "http://evil.example.com"
    r2 = http_request(
        "OPTIONS",
        f"{args.base_url}/api/quick/search",
        {"Origin": random_origin, "Access-Control-Request-Method": "POST"},
    )
    ok2, detail2 = check_header_value(r2, "access-control-allow-origin", args.origin)
    # Should NOT echo the random origin
    ok2 = ok2 and args.origin not in str(r2[1].get("access-control-allow-origin", ""))
    check("CORS does not echo random origin", ok2, f"origin={args.origin} not in response")

    # 10. GET /api/quick/library/videos without X-Library-Id -> 400 library_id_required
    r = http_request("GET", f"{args.base_url}/api/quick/library/videos")
    ok, detail = check_status_only(r, 400)
    check("GET /api/quick/library/videos no library id -> 400", ok, detail)
    if ok:
        try:
            body = json.loads(r[2])
            ok2 = body.get("code") == "library_id_required"
            check("library_id_required code", ok2, f"code={body.get('code')}")
        except (json.JSONDecodeError, UnicodeDecodeError):
            ok2 = False
            check("library_id_required code", ok2, f"invalid JSON: {r[2][:100]}")

    # 11. POST /api/quick/search no key -> 400 api_key_required (only when expect-server-key off)
    if args.expect_server_key == "off":
        # Create a tiny dummy file
        dummy_file = b"\x00\x00\x00\x00"
        r = post_multipart(
            f"{args.base_url}/api/quick/search",
            fields={"query": "test", "language": "english"},
            files={"video": ("dummy.mp4", dummy_file, "video/mp4")},
        )
        ok, detail = check_status_only(r, 400)
        check("POST /api/quick/search no key -> 400", ok, detail)
        if ok:
            try:
                body = json.loads(r[2])
                ok2 = body.get("code") == "api_key_required"
                check("api_key_required code", ok2, f"code={body.get('code')}")
            except (json.JSONDecodeError, UnicodeDecodeError):
                ok2 = False
                check("api_key_required code", ok2, f"invalid JSON: {r[2][:100]}")
    else:
        check("server key on (skipping 400 api_key_required)", True, "not checked when --expect-server-key on")

    results.print_table()
    return 0 if results.all_passed() else 1


if __name__ == "__main__":
    sys.exit(main())
