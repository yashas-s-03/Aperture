from __future__ import annotations

import asyncio
import json
import logging
import math
import mimetypes
import os
import threading
from contextlib import asynccontextmanager
from dataclasses import replace
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from query_retrieval import api as query_api
from query_retrieval.models import (
    SearchRequest,
    SearchResponse,
    VerifyRequest,
    VerifyResponse,
)

from .config import Settings
from .debug_jobs import JobManager, TERMINAL_JOB_STATUSES, sanitize
from .library import (
    LibraryReadError,
    collection_health,
    get_window,
    list_library_diagnostics,
    list_videos,
    list_windows,
    media_path_for_window,
)
from .preflight import model_statuses
from .probe import VideoProbeError
from .upload_guard import UploadTooLargeError
from .server_key_budget import ServerKeyBudgetExhausted
from .quick_demo import (
    ApiKeyRequiredError,
    router as quick_demo_router,
    sweep_expired_clips,
)
from .quick_index import router as quick_index_router
from .drive_connector import router as drive_router
from .drive_library import (
    LibraryIdRequiredError,
    router as drive_library_router,
)
from .request_guard import (
    RequestGuardMiddleware,
    ROUTE_CLASSES,
    SecurityHeadersMiddleware,
)
from .runtime_limits import (
    allow_server_api_key,
    clip_ttl_minutes,
    configure_logging,
    cors_allowed_origins,
    cors_allow_origin_regex,
    enable_api_docs,
    enable_console_routes,
    enable_metrics,
    log_client_ip,
    max_upload_megabytes,
    max_video_seconds,
    server_key_daily_requests,
    server_key_daily_video_minutes,
)
from .observability import (
    AccessLogMiddleware,
    RequestIdMiddleware,
    counters,
    error_payload,
    health_ready,
    uptime_seconds,
)
from .runtime_profiles import (
    RuntimeProfileError,
    get_profile,
    list_profiles_public,
    qdrant_preflight,
    redact_secrets,
    redact_validation_errors,
)
from .runtime_sessions import (
    RuntimeSessionNotFoundError,
    RuntimeSessionStore,
    parse_session_payload,
)

_sweeper_stop: threading.Event | None = None
_sweeper_thread: threading.Thread | None = None


def _sweeper_loop(stop_event: threading.Event) -> None:
    """Background clip sweeper.

    Runs one sweep at startup, then repeats every ``max(60, CLIP_TTL_MINUTES*6)``
    seconds.  Deletes only direct children of the clip root older than the TTL,
    skips symlinks, ignores errors, and stops cleanly when the event is set.
    """

    interval = max(60, clip_ttl_minutes() * 6)
    sweep_expired_clips()  # one sweep at startup
    while not stop_event.wait(interval):
        sweep_expired_clips()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Start the clip sweeper on startup and stop it cleanly on shutdown."""

    global _sweeper_stop, _sweeper_thread
    _sweeper_stop = threading.Event()
    _sweeper_thread = threading.Thread(
        target=_sweeper_loop, args=(_sweeper_stop,), daemon=True
    )
    _sweeper_thread.start()
    try:
        yield
    finally:
        _sweeper_stop.set()
        _sweeper_thread.join(timeout=5)


app = FastAPI(
    title="Processing Debug API",
    lifespan=lifespan,
    docs_url=None if not enable_api_docs() else "/docs",
    redoc_url=None if not enable_api_docs() else "/redoc",
    openapi_url=None if not enable_api_docs() else "/openapi.json",
)
logger = logging.getLogger(__name__)
configure_logging()

MULTIPART_PARSE_ERROR = "There was an error parsing the body"
# Starlette changed this detail string across releases; recognise both so the
# actionable recovery message survives a dependency upgrade.
_MULTIPART_PARSE_DETAILS = frozenset(
    {MULTIPART_PARSE_ERROR, "Invalid multipart data."}
)
MULTIPART_RECOVERY_MESSAGE = (
    "The upload could not be read. Re-select the video and retry, keeping this page open until the upload completes."
)

app.add_middleware(
    RequestGuardMiddleware,
    route_classes=ROUTE_CLASSES,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_allowed_origins(),
    allow_origin_regex=cors_allow_origin_regex(),
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RequestIdMiddleware)
app.add_middleware(
    AccessLogMiddleware, log_client_ip=log_client_ip()
)
# Console/dev routes are dev tooling.  When ENABLE_CONSOLE_ROUTES is false
# (the Docker image sets it), they return 404 so the hosted image serves only
# the Vite app.  The quick/product routes (/api/quick/*, /api/runtime/*) are
# always available.
_CONSOLE_ROUTE_PREFIXES = (
    "/api/processing",
    "/api/index",
    "/api/query",
    "/api/test-assets",
)


class ConsoleRouteMiddleware:
    """404 console routes when ENABLE_CONSOLE_ROUTES is false."""

    def __init__(self, app: Any) -> None:
        self.app = app

    async def __call__(self, scope: dict[str, Any], receive: Any, send: Any) -> None:
        if scope.get("type") == "http" and not enable_console_routes():
            path = scope.get("path", "")
            if path.startswith(_CONSOLE_ROUTE_PREFIXES):
                response = JSONResponse(
                    {"detail": "Console routes are disabled on this deployment."},
                    status_code=404,
                )
                await response(scope, receive, send)
                return
        await self.app(scope, receive, send)


app.add_middleware(ConsoleRouteMiddleware)


@app.exception_handler(LibraryIdRequiredError)
async def _library_id_required_handler(_request, _exc):
    return JSONResponse(
        status_code=400,
        content={
            "detail": "An X-Library-Id header is required to scope Drive data to one browser.",
            "code": "library_id_required",
        },
    )


@app.exception_handler(ApiKeyRequiredError)
async def _api_key_required_handler(_request, exc):
    return JSONResponse(
        status_code=400,
        content={"detail": exc.detail, "code": "api_key_required"},
    )


@app.exception_handler(ServerKeyBudgetExhausted)
async def _server_key_budget_exhausted_handler(_request, exc):
    return JSONResponse(
        status_code=429,
        content=error_payload(exc.detail, exc.code),
    )


@app.exception_handler(UploadTooLargeError)
async def _upload_too_large_handler(_request, exc):
    return JSONResponse(
        status_code=413,
        content=error_payload(exc.detail, exc.code),
    )


@app.exception_handler(HTTPException)
async def _http_exception_handler(_request, exc):
    """Render every HTTPException through the safe error payload so no
    provider text leaks into response bodies and every error carries the
    request id."""
    return JSONResponse(
        status_code=exc.status_code,
        content=error_payload(exc.detail, getattr(exc, "code", None)),
    )


# Ephemeral by design: credentials live only in this process and are cleared on
# backend restart.  Worker integration reads private config by opaque id; HTTP
# responses always call RuntimeSession.public().
runtime_sessions = RuntimeSessionStore()
manager = JobManager(runtime_config_resolver=runtime_sessions.get_runtime_config)
query_api.set_runtime_session_resolver(runtime_sessions.get_runtime_config)

# A single worker matches the in-memory, process-local design: rate limits,
# runtime sessions and libraries live in one process. Warn if an operator has
# configured more, since they would diverge across processes.
_web_concurrency = int(os.environ.get("WEB_CONCURRENCY", "1"))
if _web_concurrency > 1:
    logger.warning(
        "WEB_CONCURRENCY=%s > 1: rate limits, sessions and libraries are "
        "process-local; run a single uvicorn worker.",
        _web_concurrency,
    )

if allow_server_api_key() and server_key_daily_requests() == 0 and server_key_daily_video_minutes() == 0:
    logger.warning(
        "ALLOW_SERVER_API_KEY=true but both server-key daily budgets are "
        "unlimited (SERVER_KEY_DAILY_REQUESTS=0 and "
        "SERVER_KEY_DAILY_VIDEO_MINUTES=0); anonymous traffic can drain the "
        "owner's provider quota without bound."
    )

# Stateless single-call video search and indexing; independent of the
# Qdrant-backed pipeline above.
app.include_router(quick_demo_router)
app.include_router(quick_index_router)
app.include_router(drive_router)
app.include_router(drive_library_router)

# Local evaluation corpus, served read-only so the Tests page can play the
# actual files it describes.
_TEST_ASSETS = Path(__file__).resolve().parent.parent / "test_assets" / "asset_library" / "media"
if _TEST_ASSETS.is_dir():
    app.mount("/api/test-assets", StaticFiles(directory=str(_TEST_ASSETS)), name="test-assets")


# An API-based indexing job deliberately owns only per-upload tuning.  Cloud
# endpoint, collection, provider/model contract, and credentials live in the
# opaque runtime session and are applied immediately before execution.  This
# allowlist keeps callers from smuggling a secret-shaped value into the public
# job configuration or overriding the session's immutable embedding contract.
_API_JOB_CONFIG_FIELDS = frozenset(
    {
        "profile_id",
        "runtime_session_id",
        "window_seconds",
        "stride_seconds",
        "max_windows",
        "index_qdrant",
    }
)


def _api_job_config_error() -> ValueError:
    """Return a generic rejection that never reflects submitted config data."""

    return ValueError(
        "API-based indexing accepts only the active runtime session and "
        "per-upload window/index settings. Configure cloud endpoints, "
        "providers, models, and credentials in the active runtime session."
    )


def _positive_api_job_number(value, field: str) -> float:
    """Validate an API job tuning value without echoing its submitted value."""

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(  # noqa: TRY004 - API input errors share one public 400 contract
            f"API-based {field} must be a positive number"
        )
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise ValueError(f"API-based {field} must be a positive number")
    return number


def _normalize_api_job_configuration(config: dict, session) -> dict:
    """Return the only public, non-secret configuration valid for an API job.

    The session object is trusted backend state.  All fields it owns are
    intentionally excluded here so public job history can never contain a
    Qdrant endpoint/key, provider choice, model identifier, or profile schema.
    """

    if set(config) - _API_JOB_CONFIG_FIELDS:
        raise _api_job_config_error()
    profile_id = config.get("profile_id")
    if not isinstance(profile_id, str) or profile_id != session.profile.id:
        raise ValueError("Runtime session profile does not match the indexing job")
    session_id = config.get("runtime_session_id")
    if not isinstance(session_id, str) or not session_id.strip():
        raise ValueError("API-based indexing requires an active runtime session")

    normalized = {
        "profile_id": session.profile.id,
        "runtime_session_id": session_id,
    }
    if "window_seconds" in config:
        normalized["window_seconds"] = _positive_api_job_number(
            config["window_seconds"], "window_seconds"
        )
    if "stride_seconds" in config:
        normalized["stride_seconds"] = _positive_api_job_number(
            config["stride_seconds"], "stride_seconds"
        )
    effective_window = normalized.get(
        "window_seconds", float(session.configuration["window_seconds"])
    )
    effective_stride = normalized.get(
        "stride_seconds", float(session.configuration["stride_seconds"])
    )
    if effective_stride > effective_window:
        raise ValueError("API-based stride_seconds must not exceed window_seconds")
    if "max_windows" in config:
        value = config["max_windows"]
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(float(value))
            or int(value) != value
            or value < 0
        ):
            raise ValueError("API-based max_windows must be a whole number greater than or equal to zero")
        normalized["max_windows"] = int(value)
    if "index_qdrant" in config:
        if not isinstance(config["index_qdrant"], bool):
            raise ValueError("API-based index_qdrant must be true or false")
        normalized["index_qdrant"] = config["index_qdrant"]
    return normalized


@app.exception_handler(RequestValidationError)
def safe_request_validation_error(
    _request: Request, exc: RequestValidationError
):
    """Prevent FastAPI's default 422 body from reflecting API keys.

    ``Field(exclude=True)`` protects successful response serialisation, but
    not Pydantic's default validation diagnostics.  Query and verification
    requests can still be malformed before their route handler runs, so make
    the app-level 422 response follow the same redaction rule as runtime
    session endpoints.
    """

    return JSONResponse(
        status_code=422,
        content={"detail": redact_validation_errors(exc.errors())},
    )


@app.exception_handler(StarletteHTTPException)
def friendly_upload_parse_error(request: Request, exc: StarletteHTTPException):
    """Make FastAPI's opaque pre-endpoint multipart error actionable.

    File/Form parameters are parsed before ``create_job`` is invoked, so this
    narrow handler is the only place to recover from a malformed or interrupted
    upload without changing unrelated API errors.
    """
    if (
        request.url.path == "/api/processing/jobs"
        and exc.status_code == 400
        and exc.detail in _MULTIPART_PARSE_DETAILS
    ):
        cause = type(exc.__cause__).__name__ if exc.__cause__ else "unknown"
        logger.warning("Processing upload multipart parse failed (cause=%s)", cause)
        return JSONResponse(status_code=400, content={"detail": MULTIPART_RECOVERY_MESSAGE})
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers=exc.headers,
    )


def media_response(path, request: Request):
    """Serve a local indexed upload with browser range-request support.

    Starlette's ``FileResponse`` parses the Range header (``bytes=a-b``,
    ``bytes=a-``, ``bytes=-n``), clamps to the file size, streams the file in
    chunks, returns 206 with ``Content-Range``/``Accept-Ranges`` for a
    satisfiable range, and 416 with ``Content-Range: bytes */size`` when the
    range is unsatisfiable. Range support is available in Starlette >= 0.27;
    requirements-api.txt pins a floor accordingly.
    """

    content_type = mimetypes.guess_type(path.name)[0] or "video/mp4"
    return FileResponse(path, media_type=content_type)


def job_or_404(job_id):
    try:
        return manager.get(job_id)
    except KeyError:
        raise HTTPException(404, "Job not found")


@app.get("/api/processing/preflight")
def preflight():
    return {
        "models": [
            x.model_dump() for x in model_statuses(Settings.from_env(), "selection_only")
        ]
    }


# --- Runtime profile and credential-session API ----------------------------
#
# API clients post keys once to create a session, then only pass the opaque
# session id to later calls.  The endpoint intentionally reads raw JSON rather
# than a Pydantic request model: FastAPI's default validation error can echo an
# invalid input value, which is unacceptable for credential-bearing requests.


async def _runtime_json(request: Request) -> dict:
    try:
        payload = await request.json()
    except Exception as exc:
        raise HTTPException(400, "Runtime session body must be valid JSON") from exc
    if not isinstance(payload, dict):
        raise HTTPException(400, "Runtime session body must be a JSON object")
    return payload


def _runtime_http_error(exc: Exception) -> HTTPException:
    if isinstance(exc, RuntimeSessionNotFoundError):
        return HTTPException(404, "Runtime session was not found")
    if isinstance(exc, RuntimeProfileError):
        # Runtime-profile validation errors name fields but never echo a key.
        return HTTPException(400, detail="Invalid runtime session configuration.")
    # Do not log the exception text or traceback here: a third-party client or
    # malformed request can embed a credential in either one.
    logger.error("Unexpected runtime-session failure (%s)", type(exc).__name__)
    return HTTPException(500, "Runtime session request could not be completed")


@app.get("/api/runtime/profiles")
def runtime_profiles():
    """List browser-safe profile contracts and selectable provider options."""

    return {"profiles": list_profiles_public()}


@app.post("/api/runtime/session", status_code=201)
async def create_runtime_session(request: Request):
    """Create an opaque, in-memory credential session for one profile."""

    try:
        profile_id, configuration, credentials = parse_session_payload(
            await _runtime_json(request)
        )
        return runtime_sessions.create(
            profile_id, configuration, credentials
        ).public()
    except Exception as exc:
        raise _runtime_http_error(exc) from exc


@app.get("/api/runtime/session/{session_id}")
def get_runtime_session(session_id: str):
    try:
        return runtime_sessions.get(session_id).public()
    except Exception as exc:
        raise _runtime_http_error(exc) from exc


@app.put("/api/runtime/session/{session_id}")
async def update_runtime_session(session_id: str, request: Request):
    """Update setup values without returning, logging, or persisting keys."""

    try:
        payload = await _runtime_json(request)
        # Profile changes intentionally create a fresh session so an existing
        # worker cannot cross an embedding schema boundary midway through a run.
        if "profile_id" in payload:
            current = runtime_sessions.get(session_id)
            if payload["profile_id"] != current.profile.id:
                raise RuntimeProfileError(
                    "Changing runtime profile requires creating a new runtime session"
                )
            payload = dict(payload)
            del payload["profile_id"]
        profile_id, configuration, credentials = parse_session_payload(
            {"profile_id": runtime_sessions.get(session_id).profile.id, **payload}
        )
        # ``profile_id`` is checked above and retained only to use the same
        # strict payload parser as creation.
        del profile_id
        return runtime_sessions.update(
            session_id,
            configuration=configuration,
            credentials=credentials,
        ).public()
    except Exception as exc:
        raise _runtime_http_error(exc) from exc


@app.delete("/api/runtime/session/{session_id}", status_code=204)
def delete_runtime_session(session_id: str):
    try:
        runtime_sessions.close(session_id)
        return Response(status_code=204)
    except Exception as exc:
        raise _runtime_http_error(exc) from exc


@app.post("/api/runtime/session/{session_id}/preflight")
def preflight_runtime_session(session_id: str):
    """Run the read-only Qdrant Cloud connectivity/schema preflight."""

    try:
        session = runtime_sessions.get(session_id)
        return qdrant_preflight(session.validated_setup())
    except Exception as exc:
        raise _runtime_http_error(exc) from exc


@app.get("/api/runtime/metrics")
def runtime_metrics():
    """In-memory request counters, exposed only when ENABLE_METRICS=true."""

    if not enable_metrics():
        raise HTTPException(
            status_code=404,
            detail={"code": "metrics_disabled"},
        )
    return {
        "counters": counters(),
        "uptime_seconds": round(uptime_seconds(), 1),
    }


@app.get("/api/runtime/limits")
def runtime_limits_endpoint():
    """Return only numbers and booleans describing the configured limits."""

    return {
        "max_upload_mb": max_upload_megabytes(),
        "max_video_minutes": round(max_video_seconds() / 60, 1),
        "server_key_available": allow_server_api_key()
        and bool(
            os.environ.get("GEMINI_API_KEY", "").strip()
            or os.environ.get("OPENAI_API_KEY", "").strip()
        ),
        "clip_ttl_minutes": clip_ttl_minutes(),
    }


@app.get("/health/ready")
def health_ready_endpoint():
    """Readiness probe: pings Qdrant when configured."""

    from .config import Settings

    settings = Settings.from_env()
    return health_ready(settings.qdrant_url, settings.qdrant_timeout_seconds)


@app.post("/api/processing/jobs", status_code=201)
async def create_job(video: UploadFile = File(...), configuration: str = Form("{}")):
    try:
        config = json.loads(configuration)
        if not isinstance(config, dict):
            raise ValueError("Job configuration must be a JSON object")
        if config.get("profile_id") == "api-gemini-free-v1":
            session_id = config.get("runtime_session_id")
            if not isinstance(session_id, str) or not session_id.strip():
                raise ValueError("API-based indexing requires an active runtime session")
            # Fail before storing the upload if the opaque session expired.
            session = runtime_sessions.get(session_id)
            if session.profile.id != config.get("profile_id"):
                raise ValueError("Runtime session profile does not match the indexing job")
            config = _normalize_api_job_configuration(config, session)
        # Stream the upload straight into the job directory instead of holding
        # it in a BytesIO first (a large upload would otherwise double in RAM).
        try:
            job = manager.create(video.filename or "", video.file, config)
        except UploadTooLargeError:
            raise
        finally:
            await video.close()
        return job.public()
    except (ValueError, VideoProbeError, RuntimeSessionNotFoundError, json.JSONDecodeError):
        raise HTTPException(400, detail="Invalid job configuration.")


@app.get("/api/processing/jobs/{job_id}")
def get_job(job_id: str):
    return job_or_404(job_id).public()


@app.post("/api/processing/jobs/{job_id}/start")
def start_job(job_id: str):
    try:
        return manager.start(job_id).public()
    except KeyError as exc:
        raise HTTPException(404, "Job not found") from exc
    except RuntimeError:
        raise HTTPException(409, detail="Processing job could not be started.")


@app.post("/api/processing/jobs/{job_id}/cancel")
def cancel_job(job_id: str):
    try:
        return manager.cancel(job_id).public()
    except KeyError as exc:
        raise HTTPException(404, "Job not found") from exc


@app.get("/api/processing/jobs/{job_id}/events")
async def events(job_id: str):
    job = job_or_404(job_id)

    async def stream():
        sent = 0
        while True:
            while sent < len(job.events):
                yield f"data: {json.dumps(job.events[sent])}\n\n"
                sent += 1
            if job.status in TERMINAL_JOB_STATUSES:
                break
            # Yield control instead of occupying a worker thread per client.
            await asyncio.sleep(0.25)

    return StreamingResponse(stream(), media_type="text/event-stream")


@app.get("/api/processing/jobs/{job_id}/activity")
def activity(job_id: str, limit: int = 400):
    """Return the browser-safe diagnostic timeline without a full job payload."""
    job = job_or_404(job_id)
    bounded_limit = max(1, min(limit, 400))
    return {"activity": sanitize(job.activity[-bounded_limit:])}


@app.get("/api/processing/jobs/{job_id}/windows")
def windows(job_id: str):
    return {"windows": job_or_404(job_id).windows}


@app.get("/api/processing/jobs/{job_id}/windows/{window_index}")
def window(job_id: str, window_index: int):
    job = job_or_404(job_id)
    try:
        return next(x for x in job.windows if x["index"] == window_index)
    except StopIteration:
        raise HTTPException(404, "Window not found")


@app.post("/api/processing/jobs/{job_id}/windows/{window_index}/evaluation")
def evaluation(job_id: str, window_index: int, label: dict):
    job = job_or_404(job_id)
    job.evaluations[str(window_index)] = sanitize(label)
    (job.directory / "evaluation.json").write_text(
        json.dumps(job.evaluations, indent=2), encoding="utf-8"
    )
    return {"saved": True}


@app.get("/api/processing/jobs/{job_id}/video")
def video(job_id: str, request: Request):
    job = job_or_404(job_id)
    return media_response(job.video_path, request)


@app.get("/api/processing/jobs/{job_id}/frames/{window_index}")
def frames(job_id: str, window_index: int):
    row = window(job_id, window_index)
    return {"window_index": window_index, "frames": row.get("frames", [])}


@app.get("/api/processing/jobs/{job_id}/exports/{export_type}")
def export(job_id: str, export_type: str):
    allowed = {
        "report": "processing_report.json",
        "windows": "window_debug.jsonl",
        "selector": "selector_trace.csv",
        "transcript": "transcript.json",
        "vlm": "vlm_outputs.json",
        "errors": "errors.json",
        "config": "redacted_configuration.json",
        "activity": "activity.json",
        "evaluation": "../evaluation.json",
    }
    if export_type not in allowed:
        raise HTTPException(404, "Export not found")
    job = job_or_404(job_id)
    path = (job.directory / "exports" / allowed[export_type]).resolve()
    if job.directory not in path.parents or not path.is_file():
        raise HTTPException(404, "Export unavailable")
    return FileResponse(path, filename=path.name)


# --- Persistent indexed-library read model ---------------------------------


def _library_runtime(
    *, runtime_session_id: str | None = None, profile_id: str | None = None
) -> tuple[Settings, dict[str, int], tuple[str, ...]]:
    """Resolve a library/query view without ever returning cloud credentials."""

    resolved_profile_id = profile_id or "self-hosted-v1"
    profile = get_profile(resolved_profile_id)
    expected = {vector.name: vector.dimensions for vector in profile.vectors}
    if profile.qdrant_target == "local":
        base = Settings.from_env()
        return replace(base, collection_name=profile.collection_name), expected, ()
    if not runtime_session_id:
        raise HTTPException(400, "This API-based library requires the active runtime session")
    runtime = runtime_sessions.get_runtime_config(runtime_session_id)
    if runtime.get("runtime_profile_id") != profile.id:
        raise HTTPException(400, "Runtime session profile does not match the selected library")
    vector_store_target = str(runtime.get("vector_store_target") or "cloud")
    settings = replace(
        Settings.from_env(),
        qdrant_url=str(runtime["qdrant_url"]),
        qdrant_api_key=(
            str(runtime.get("qdrant_api_key") or "")
            if vector_store_target == "cloud"
            else None
        ),
        qdrant_timeout_seconds=float(runtime.get("qdrant_timeout_seconds", 10)),
        collection_name=profile.collection_name,
    )
    return settings, expected, tuple(
        value for key, value in runtime.items() if "key" in key.lower() and isinstance(value, str)
    )


def _redact_library_health(health: dict, secrets: tuple[str, ...]) -> dict:
    return redact_secrets(health, secrets)


def _library_http_error(
    operation: str,
    error: Exception,
    secrets: tuple[str, ...] = (),
) -> HTTPException:
    """Return the useful, redacted reason that the Library read failed."""

    if isinstance(error, LibraryReadError):
        detail = str(error)
    else:
        detail = (
            f"Library {operation.replace('_', ' ')} failed "
            f"({type(error).__name__}): {error}. "
            "Review Library diagnostics and retry."
        )
    safe_detail = str(redact_secrets(detail, secrets))
    logger.warning("Library %s failed: %s", operation, safe_detail)
    return HTTPException(503, safe_detail)


@app.get("/api/diagnostics/library")
def library_diagnostics(limit: int = 50):
    """Safe, persistent diagnostics for Library reads after indexing completes."""

    return {"diagnostics": list_library_diagnostics(limit=max(1, min(limit, 500)))}


@app.get("/api/index/health")
def index_health(
    runtime_session_id: str | None = None, profile_id: str | None = None
):
    secrets: tuple[str, ...] = ()
    try:
        settings, expected, secrets = _library_runtime(
            runtime_session_id=runtime_session_id, profile_id=profile_id
        )
        return _redact_library_health(
            collection_health(settings, expected_vector_dims=expected), secrets
        )
    except HTTPException:
        raise
    except Exception as exc:  # noqa: BLE001 - return a safe connection diagnosis
        raise _library_http_error("collection_health", exc, secrets) from exc


@app.get("/api/index/videos")
def indexed_videos(
    limit: int = 500,
    runtime_session_id: str | None = None,
    profile_id: str | None = None,
):
    secrets: tuple[str, ...] = ()
    try:
        settings, _expected, secrets = _library_runtime(
            runtime_session_id=runtime_session_id, profile_id=profile_id
        )
        return {"videos": list_videos(settings=settings, limit=limit)}
    except HTTPException:
        raise
    except Exception as exc:  # noqa: BLE001
        raise _library_http_error("indexed_videos", exc, secrets) from exc


@app.get("/api/index/windows")
def indexed_windows(
    video_id: str | None = None,
    limit: int = 100,
    vectors: bool = False,
    runtime_session_id: str | None = None,
    profile_id: str | None = None,
):
    secrets: tuple[str, ...] = ()
    try:
        settings, _expected, secrets = _library_runtime(
            runtime_session_id=runtime_session_id, profile_id=profile_id
        )
        result = list_windows(
            settings=settings, video_id=video_id, limit=limit, include_vectors=vectors
        )
        return {"windows": result["windows"], "truncated": result.get("truncated", False)}
    except HTTPException:
        raise
    except Exception as exc:  # noqa: BLE001
        raise _library_http_error("indexed_windows", exc, secrets) from exc


@app.get("/api/index/windows/{window_id}")
def indexed_window(
    window_id: str,
    vectors: bool = True,
    runtime_session_id: str | None = None,
    profile_id: str | None = None,
):
    secrets: tuple[str, ...] = ()
    try:
        settings, _expected, secrets = _library_runtime(
            runtime_session_id=runtime_session_id, profile_id=profile_id
        )
        record = get_window(window_id, settings=settings, include_vectors=vectors)
    except HTTPException:
        raise
    except Exception as exc:  # noqa: BLE001
        raise _library_http_error("indexed_window", exc, secrets) from exc
    if record is None:
        raise HTTPException(404, "Indexed window not found")
    return record


@app.get("/api/index/media/{window_id}")
def indexed_media(
    window_id: str,
    request: Request,
    runtime_session_id: str | None = None,
    profile_id: str | None = None,
):
    secrets: tuple[str, ...] = ()
    try:
        settings, _expected, secrets = _library_runtime(
            runtime_session_id=runtime_session_id, profile_id=profile_id
        )
        path = media_path_for_window(window_id, settings=settings)
    except HTTPException:
        raise
    except Exception as exc:  # noqa: BLE001
        raise _library_http_error("indexed_media", exc, secrets) from exc
    if path is None:
        raise HTTPException(404, "Indexed media is unavailable")
    return media_response(path, request)


# --- Query API wrappers -----------------------------------------------------
# Kept in the same FastAPI process as indexing, but lazy model loading stays
# inside query_api so opening the upload UI never triggers query-model work.


@app.post("/api/query/search", response_model=SearchResponse)
def query_search(request: SearchRequest):
    return query_api.search(request)


@app.post("/api/query/verify", response_model=VerifyResponse)
def query_verify(request: VerifyRequest):
    return query_api.verify(request)


@app.get("/api/query/health")
def query_health():
    return query_api.health()
