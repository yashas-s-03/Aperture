# Backend container for the quick search / indexing API.
#
# ffmpeg and ffprobe are the reason this is a container rather than a
# serverless function: every request cuts, transcodes, or samples video.
FROM python:3.12-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd -r aperture \
    && useradd -r -g aperture aperture

WORKDIR /app

# Pinned dependency lock generated from requirements-api.txt. Regenerate with:
#   uv pip compile requirements-api.txt --output-file requirements-api.lock.txt
COPY requirements-api.lock.txt ./
RUN pip install --no-cache-dir -r requirements-api.lock.txt

COPY processing_indexing ./processing_indexing
COPY query_retrieval ./query_retrieval

# JobManager creates this directory eagerly at import time.  The image runs
# as the unprivileged user below, so it must exist and be owned by that user.
RUN mkdir -p /app/processing_jobs \
    && chown -R aperture:aperture /app/processing_jobs

ENV PYTHONUNBUFFERED=1 \
    QUERY_LOW_MEMORY_MODE=1 \
    PORT=8000 \
    # Console routes (/api/processing/*, /api/index/*, /api/query/*, ...)
    # are dev tooling; the hosted image serves only the Vite app.
    ENABLE_CONSOLE_ROUTES=false \
    # Docs and schema are dev tooling too, and the app defaults them on.
    ENABLE_API_DOCS=false

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
    CMD sh -c 'python -c "import urllib.request; urllib.request.urlopen(\"http://127.0.0.1:${PORT:-8000}/health/ready\", timeout=2)"'

# Single worker matches the in-memory, process-local design; run as a
# non-root user.
USER aperture
CMD ["sh", "-c", "uvicorn processing_indexing.debug_api:app --host 0.0.0.0 --port ${PORT} --workers 1 --timeout-keep-alive 120"]
