"""Environment-variable documentation cannot drift.

Every environment variable read by ``processing_indexing`` and
``query_retrieval`` (via ``os.getenv`` / ``os.environ.get`` or the
``_int``/``_bool``/``_float`` helpers) must be documented in
``.env.processing.example`` (with a default) or in the DEPLOY.md variable
table. Internal / test-only names are in the allowlist below.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKAGES = [ROOT / "processing_indexing", ROOT / "query_retrieval"]

ENV_RE = re.compile(
    r"(?:os\.getenv|os\.environ\.get)\s*\(\s*[\"']([A-Z_][A-Z0-9_]*)[\"']"
)
HELPER_RE = re.compile(
    r"(?:_int|_bool|_float)\s*\(\s*[\"']([A-Z_][A-Z0-9_]*)[\"']"
)

# Internal / test-only names: not deployment configuration an operator sets.
ALLOWLIST = {
    "HF_HOME",  # model cache directory
    "WEB_CONCURRENCY",  # process-level concurrency, not a runtime cap
    "RRF_K",  # internal fusion constant
    "QDRANT_API_KEY", "QDRANT_HOST", "QDRANT_PORT", "QDRANT_TIMEOUT_SECONDS",
    "AUDIO_DIM", "VISUAL_DIM", "SPEECH_DIM", "CAPTION_DIM",
    "BGE_M3_MODEL_NAME", "CLAP_MODEL_NAME", "XCLIP_MODEL_NAME",
    "DEFAULT_TOP_K", "ENABLE_OBJECTS", "ENABLE_OCR",
    "VLM_API_KEY", "VLM_BASE_URL",
}


def _code_names() -> set[str]:
    names: set[str] = set()
    for package in PACKAGES:
        for path in package.rglob("*.py"):
            if "/tests/" in str(path):
                continue
            src = path.read_text(encoding="utf-8", errors="replace")
            names.update(ENV_RE.findall(src))
            names.update(HELPER_RE.findall(src))
    return names


def _documented() -> set[str]:
    example = (ROOT / ".env.processing.example").read_text(encoding="utf-8")
    deploy = (ROOT / "DEPLOY.md").read_text(encoding="utf-8")
    found: set[str] = set()
    bt = chr(96)  # backtick, avoids any escaping confusion
    for text in (example, deploy):
        # NAME= at the start of a line (.env.example) and | `NAME` (DEPLOY table).
        found.update(re.findall(r"(?m)^([A-Z_][A-Z0-9_]*)=", text))
        found.update(re.findall(bt + r"([A-Z_][A-Z0-9_]*)" + bt, text))
    return found


def test_every_env_read_is_documented():
    code = _code_names()
    documented = _documented()
    missing = sorted(name for name in code if name not in documented and name not in ALLOWLIST)
    assert not missing, (
        "These env vars are read in code but not documented in "
        ".env.processing.example or DEPLOY.md:\n  "
        + "\n  ".join(missing)
    )
