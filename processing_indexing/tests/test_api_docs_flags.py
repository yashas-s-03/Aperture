"""ENABLE_API_DOCS must control both apps without disabling the contract.

FastAPI reads docs/redoc/openapi URLs once, at app construction, so the flag
is exercised in a subprocess where the module can be imported with the value
already set.  The same run also proves ``app.openapi()`` still builds the
schema when the HTTP endpoints are off; the production-path contract tests
depend on that.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]

PROBE = """
import json

from fastapi.testclient import TestClient

from {module} import app

client = TestClient(app)
statuses = {{
    path: client.get(path).status_code
    for path in ("/docs", "/redoc", "/openapi.json")
}}
schema = app.openapi()
print(json.dumps({{"statuses": statuses, "paths": len(schema.get("paths", {{}}))}}))
"""

MODULES = ("processing_indexing.debug_api", "query_retrieval.api")
PATHS = ("/docs", "/redoc", "/openapi.json")


def _probe(module: str, enabled: bool) -> dict[str, object]:
    env = {
        **os.environ,
        "ENABLE_API_DOCS": "true" if enabled else "false",
        "COLLECTION_NAME": "video_windows_query_test",
    }
    proc = subprocess.run(
        [sys.executable, "-c", PROBE.format(module=module)],
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout.strip().splitlines()[-1])


@pytest.mark.parametrize("module", MODULES)
@pytest.mark.parametrize("enabled,expected", [(False, 404), (True, 200)])
def test_docs_endpoints_follow_the_flag(module, enabled, expected):
    result = _probe(module, enabled)
    statuses = result["statuses"]
    for path in PATHS:
        assert statuses[path] == expected, (module, enabled, path, statuses)


@pytest.mark.parametrize("module", MODULES)
def test_openapi_schema_still_builds_when_docs_are_off(module):
    result = _probe(module, enabled=False)
    assert result["paths"] > 0
