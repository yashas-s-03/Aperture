# Deployment

## The short version

**Frontend goes on Vercel. Backend cannot.** Deploy the backend to a container
host (Render / Railway / Fly.io) and point the frontend at it.

## Why the backend cannot run on Vercel

Not a preference. Four hard limits, any one of which breaks it:

| Limit | Vercel | What we need |
|---|---|---|
| Request body | 4.5 MB | Video uploads of 20-650 MB |
| Function duration | 10s hobby / 60s pro | 30s typical, minutes for long video |
| Filesystem | Ephemeral, per-invocation | Clips written by one request, served by a later one |
| Binaries | No ffmpeg | Every request cuts, transcodes, or samples video |

The body-size and filesystem limits are the fatal ones: a 4.5 MB cap makes
video upload impossible, and `/tmp` is not shared between invocations, so
`GET /api/quick/clip/...` would 404 even if the search succeeded.

---

## 1. Frontend on Vercel

Project root: `video_search_frontend`

| Setting | Value |
|---|---|
| Framework preset | Vite |
| Root directory | `video_search_frontend` |
| Build command | `npm run build` (default) |
| Output directory | `dist` (default) |

`vercel.json` is already committed and handles SPA rewrites, which the app
needs because routing uses the history API (`/developer`, `/tests` etc. would
otherwise 404 on refresh).

### Environment variable (Vercel dashboard → Settings → Environment Variables)

| Name | Value | Notes |
|---|---|---|
| `VITE_SEARCH_API_URL` | `https://your-backend.onrender.com` | No trailing slash. Must be HTTPS or the browser blocks it as mixed content. |

That is the **only** variable the frontend needs. No API keys are baked into
the frontend build; anything a user types on `/developer` stays in their
browser's `sessionStorage`.

---

## 2. Backend on Render (fastest of the container hosts)

A `Dockerfile` is committed at the repository root.

1. New → Web Service → connect the repo
2. Runtime: **Docker**, root directory: repository root
3. Instance type: **at least 1 GB RAM** (ffmpeg re-encoding chunks in parallel)
4. Health check path: `/api/runtime/profiles`

### Backend environment variables

| Name | Required | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | See note | Gemini search, indexing, and voice. Also falls back to the Drive key. |
| `ALLOW_SERVER_API_KEY` | **Yes for shared keys** | Must be `true` before anonymous requests may spend the server's provider key. Defaults to **off**; without it a request without a user-supplied key gets a 400 that names this switch. |
| `ALLOWED_ORIGINS` | **Yes** | Your Vercel URL, e.g. `https://footageask.vercel.app`. Comma-separated for several. |
| `OPENAI_API_KEY` | Only for GPT models | Needed if anyone selects an OpenAI model on `/developer`. Only used when `ALLOW_SERVER_API_KEY=true`. |
| `GOOGLE_API_KEY` | Only for Drive | Drive folder listing. Falls back to `GEMINI_API_KEY` if unset. Only used when `ALLOW_SERVER_API_KEY=true`. |
| `QUICK_DEMO_MODEL` | No | Default model. Defaults to `gemini-3.1-flash-lite`. |
| `ALLOWED_ORIGIN_REGEX` | No | Defaults to `https://.*\.vercel\.app`, which already covers Vercel preview deploys. |

> **`GEMINI_API_KEY` on its own is not enough.** Provider keys are opt-in for
> server use. To run a shared-key demo set both `GEMINI_API_KEY` and
> `ALLOW_SERVER_API_KEY=true`. Leave the switch off if visitors paste their own
> key on `/developer`; their key is used for that request and never stored.

### Runtime limits (all optional)

Read from the environment at request time, so a change needs a restart but no
rebuild. Invalid or non-positive values fall back to the default.

| Name | Default | Effect |
|---|---|---|
| `MAX_UPLOAD_MB` | `700` | Largest accepted upload or Drive download. Larger requests get `413`. Raise only if your host allows it; Render caps request bodies independently. |
| `MAX_VIDEO_MINUTES` | `120` | Longest accepted video duration. Longer videos are rejected before any model call. |
| `CLIP_TTL_MINUTES` | `60` | Generated search clips are swept once they are older than this. |
| `ALLOW_SERVER_API_KEY` | `false` | Whether a request without a user key may use the server's provider key. |
| `RATE_LIMIT_PER_MINUTE` | `30` | Per-client budget for media-heavy routes. Excess gets `429` with `Retry-After: 60`. |
| `MAX_CONCURRENT_HEAVY_REQUESTS` | `2` | In-flight media-heavy requests before new ones get `503`. Tune to the instance's RAM. |
| `TRUST_PROXY_HEADERS` | `false` | Honour `X-Forwarded-For` for client identity. Set to `true` behind Render/Fly/Cloudflare or every visitor appears to be the proxy. |
| `TRUSTED_PROXY_HOPS` | `1` | How many rightmost `X-Forwarded-For` entries to skip when taking the client address. Raise it when the logged client id is a proxy address. |
| `RUNTIME_SESSION_CAP` | `200` | Maximum live in-memory runtime sessions; the oldest is evicted first. |
| `API_INDEX_CONCURRENCY` | `1` | Concurrent indexing jobs. Keep at `1` on a small instance. |
| `LOG_LEVEL` | `INFO` | Root log level (`DEBUG`, `INFO`, `WARNING`, `ERROR`). |
| `JOB_TTL_MINUTES` | `0` (off) | Finished processing jobs older than this are swept; `0` disables it. |
| `MAX_RETAINED_JOBS` | `0` (off) | Maximum finished jobs kept in memory; oldest evicted first; `0` disables it. |
| `ALLOW_SHARED_LIBRARY` | `false` | Allow a missing ``X-Library-Id`` to fall back to the shared default library. Off by default; every Drive request must carry a per-browser library id. |
| `ENABLE_CONSOLE_ROUTES` | `true` | Register the console/dev routes (/api/processing/*, /api/index/*, /api/query/*, /api/test-assets). The Docker image sets this to ``false`` so the hosted image serves only the Vite app. |
| `LOG_CLIENT_IP` | `false` | Log client IP and `xff_entries=<count>` in access logs. Off by default for privacy. |
| `ENABLE_METRICS` | `false` | Expose in-memory request counters at ``GET /api/runtime/metrics``.

### Proxy hop diagnostics

When ``LOG_CLIENT_IP=true``, each access-log line includes ``client_ip=<ip>``.
If the request also carries an ``X-Forwarded-For`` header, the line additionally
includes ``xff_entries=<count>`` where ``<count>`` is the number of comma-separated
entries in that header. This lets operators see how many proxies a request passed
through, which is useful for diagnosing routing issues behind load balancers or
edge proxies.

``xff_entries`` is only logged when both ``LOG_CLIENT_IP=true`` and an
``X-Forwarded-For`` header is present. It is not logged when ``LOG_CLIENT_IP``
is ``false`` (the default). Only the count is logged; the addresses never are.

#### Finding TRUSTED_PROXY_HOPS

`TRUSTED_PROXY_HOPS=1` is a guess for Render's proxy chain. Confirm it instead
of trusting the default:

1. Set `LOG_CLIENT_IP=true` temporarily and redeploy.
2. Open the site from a phone on mobile data and from a laptop on a different
   network, and trigger one search from each.
3. Compare the `client_ip=` values in the access log. Two different public
   addresses mean the hop count is right.
4. If the two values match, or both look like proxy/infrastructure addresses,
   raise `TRUSTED_PROXY_HOPS` by one (for example `2`) and repeat step 3.
5. Set `LOG_CLIENT_IP=false` again once the values are distinct. Leaving it on
   stores visitor addresses in logs, which is avoidable personal data.

For a public Render deployment behind its proxy, a sensible starting point is:

```text
ALLOW_SERVER_API_KEY=true
MAX_UPLOAD_MB=700
MAX_VIDEO_MINUTES=120
MAX_CONCURRENT_HEAVY_REQUESTS=2
RATE_LIMIT_PER_MINUTE=30
TRUST_PROXY_HEADERS=true
LOG_LEVEL=INFO
```


---

## 3. Where to get each key

| Key | Where | Cost |
|---|---|---|
| `GEMINI_API_KEY` | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) | Free tier available |
| `OPENAI_API_KEY` | [platform.openai.com/api-keys](https://platform.openai.com/api-keys) | Paid, per-token |
| Drive access | Same Google Cloud project as the Gemini key. **Enable the Drive API**: console → APIs & Services → Enable APIs → "Google Drive API" | Free |

Drive folders must be shared as **"anyone with the link"**. There is no OAuth
flow, deliberately.

---

## 4. Order of operations

1. Deploy the backend first, note its URL
2. Set `ALLOWED_ORIGINS` on the backend once you know the Vercel URL
3. Deploy the frontend with `VITE_SEARCH_API_URL` pointing at the backend
4. Redeploy the frontend after changing that variable — Vite inlines it at
   **build** time, so a change does not take effect until you rebuild

## 5. Checking it works

```bash
curl https://your-backend.example.com/api/runtime/profiles
```

Then open the Vercel URL and run a search. If the browser console shows a CORS
error, `ALLOWED_ORIGINS` does not match your actual Vercel origin.

## 6. Production checklist

### Render (backend) — set in the dashboard → Environment Variables

| Variable | Set to | Consequence if unset |
|---|---|---|
| `ALLOW_SERVER_API_KEY` | `true` for a shared-key demo | Anonymous requests get `400` naming the switch; no key is spent. **Required** unless every visitor pastes a key. |
| `GEMINI_API_KEY` | your key | Shared-key requests fail; Drive falls back to it. |
| `ALLOWED_ORIGINS` | `https://your-app.vercel.app` | Only `localhost` + `*.vercel.app` pass CORS; a custom domain fails. |
| `MAX_UPLOAD_MB` | `200` (≤1 GB RAM) | Defaults to `700`; a single request can hold ~2× the file in RAM and OOM a small instance. |
| `MAX_CONCURRENT_HEAVY_REQUESTS` | `2` | Defaults to `2`; one client can exhaust RAM/quota without it. |
| `RATE_LIMIT_PER_MINUTE` | `30` | Defaults to `0` (unlimited). |
| `TRUST_PROXY_HEADERS` | `true` behind Render | Every visitor appears to be the proxy IP; rate limits become global. |
| `LOG_LEVEL` | `INFO` | Defaults to `INFO`. |

The image sets `ENABLE_CONSOLE_ROUTES=false` and runs a single uvicorn worker
(`--workers 1`); do not override `WEB_CONCURRENCY > 1`, because rate limits,
sessions and libraries are process-local.

**Health-check path:** `GET /api/runtime/profiles` (200 when healthy).

**What a restart/redeploy wipes:** every in-memory Drive library, every
processing job, every runtime session, and all generated clips. Clients must
re-index after a redeploy.

**Recommended `MAX_UPLOAD_MB`:** `200` for instances up to 1 GB RAM; `700` only
if the host allows large request bodies and has the RAM.

**Rollback:** revert the Docker image tag/commit and redeploy; the previous
image is still available until the new one is confirmed healthy. There is no
database migration because state is ephemeral.

### Vercel (frontend) — set in the dashboard → Environment Variables

| Variable | Set to | Consequence if unset |
|---|---|---|
| `VITE_SEARCH_API_URL` | `https://your-backend.onrender.com` | Browser calls `http://localhost:8000`; every request fails. |

No trailing slash; must be HTTPS (mixed-content blocking otherwise). This is
inlined at **build** time, so redeploy the frontend after changing it.

## Known constraints in production

## Staging checklist

Before deploying to production, run the smoke test scripts to verify the
backend is correctly configured:

1. **Build and smoke-test the Docker image locally:**

   ```bash
   # Build the image
   docker build -t aperture:smoke .

   # Run the smoke test script (builds, runs, tests, cleans up)
   python scripts/docker_smoke.py
   ```

   The `docker_smoke.py` script builds the image, runs it with no keys on a
   free port, waits for the healthcheck, runs `scripts/smoke_hosted.py`
   against it, asserts container-only facts (non-root user, torch not
   importable, `ENABLE_CONSOLE_ROUTES=false`), and removes the container.

2. **Smoke test a live deployment:**

   ```bash
   # Test against a running deployment
   python scripts/smoke_hosted.py \
       --base-url https://your-backend.onrender.com \
       --origin https://your-frontend.vercel.app \
       --expect-server-key off \
       --expect-docs off \
       --expect-console off \
       --expect-metrics off
   ```

   This checks:
   - `/api/runtime/profiles` returns 200
   - `/api/runtime/limits` returns 200 with only numeric/boolean values
   - `/health/ready` returns 200
   - Console routes (`/api/processing/jobs`) return 404
   - `/openapi.json` returns 404 (docs disabled)
   - `/api/runtime/metrics` returns 404 (metrics disabled)
   - Security headers are present
   - `X-Request-Id` is echoed back
   - CORS preflight allows your Vercel origin
   - `GET /api/quick/library/videos` without `X-Library-Id` returns 400
   - Anonymous `POST /api/quick/search` returns 400 `api_key_required`

   See `scripts/smoke_hosted.py --help` for all options.

---

## Known constraints in production

- **Cold starts.** Render's free tier sleeps after inactivity; the first
  request can take ~50s to wake. Use a paid instance for a live demo.
- **Upload time.** A 600 MB video over a conference connection is the slowest
  part of the run, not the model.
- **Clip lifetime.** Cut clips live in the container's temp directory, are swept
  after `CLIP_TTL_MINUTES` (default 60), and are lost on restart or redeploy.
  Fine for a demo; a persistent store would be needed for anything real.
- **Drive library scope.** The in-memory Drive index is keyed by a per-browser
  `X-Library-Id`. Two browsers do not see each other's videos, and a backend
  restart empties every library.
