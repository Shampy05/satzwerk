---
status: accepted
---

# Privacy, telemetry, and security boundaries

Learner drafts, invite tokens, and password-reset tokens are sensitive. We enforce strict boundaries across HTTP headers, authentication flows, observability pipelines, and the demo UI so sensitive data never leaks into logs, error trackers, traces, browser referrers, or error responses.

## Decisions

### Token and enumeration boundaries
- **URL token pages set `Referrer-Policy: no-referrer` (and `Cache-Control: no-store` on reset):** `/ai/demo` receives `?invite=<token>` and `/auth/reset-password` receives the reset token in the URL. Both pages strip or withhold the `Referer` header, and `/auth/reset-password` disables caching and third-party asset loading so tokens never leak to external hosts or caches.
- **Invite-first registration without address echo:** `register_user` calls `claim_invite` before looking up existing users so uninvited callers cannot enumerate registered accounts. Mismatched invite errors never echo the invited email address because an invite link may have been forwarded.
- **Indistinguishable 404s for cross-user resources:** Accessing another user's Draft or Writing Task returns the same `404` error as a non-existent resource.

### Observability and telemetry boundaries
- **LangSmith disabled in production by default (D30):** LangSmith traces contain full learner drafts. In `ENVIRONMENT=production`, all LangSmith/LangChain tracing env vars are forced to `"false"` unless `LANGSMITH_ALLOW_IN_PRODUCTION=true` is explicitly set.
- **Sentry privacy and tracing ownership:** Sentry sets `stack_frame_variables: False` (frame locals would capture `draft`), `user_info: False`, `http_bodies: []`, and `gen_ai: {inputs: False, outputs: False}`. `SENTRY_TRACES_SAMPLE_RATE` defaults to `None` rather than `0.0`: `None` disables Sentry tracing completely so OpenTelemetry owns tracing, whereas `0.0` would still continue incoming traces.
- **Explicit Sentry reporting for 422 LLM exhaustion:** Ordinary `AppException` 4xx responses are excluded from Sentry, but `CardGenerationFailedException` and `WritingTaskGenerationFailedException` are reported explicitly via `sentry_sdk.capture_message` because they indicate an LLM retry loop failed.
- **OpenTelemetry configuration:** `/health` is excluded from FastAPI tracing because liveness/readiness probes are noisy and unrelated to user latency. `OTEL_SEMCONV_STABILITY_OPT_IN=http` is set before instrumentor initialization so HTTP metrics use stable semantic conventions (`http.server.request.duration`, `http.route`, `http.response.status_code`). `OTEL_EXPORTER_OTLP_HEADERS` is read through `Settings` so `.env` files work (the OTel SDK does not read `.env`). `SENTRY_RELEASE` (baked in at image build time) is reused as OTel `service.version`.
- **Unified structured logging:** Third-party loggers (`uvicorn*`, `LiteLLM*`) have their import-time handlers cleared and `propagate = True` set so all logs share one formatter; `logging.captureWarnings(True)` routes Python warnings as structured `py.warnings` events.
- **Grafana Cloud default receiver replacement:** `scripts/grafana_cloud_push.py` replaces Grafana Cloud's stock default contact point (`None`, `""`, `"empty"`, `"grafana-default-email"`) because it has no addresses and would silently drop alerts outside the Satzwerk folder; any user-configured receiver is preserved.

### Demo UI (`src/ai/demo_html.py`) security and session boundaries
- **Tokens in `localStorage` require strict output escaping:** Keeping access/refresh tokens in `localStorage` preserves sessions across reloads, with the trade-off that any XSS could read them. All learner and Card text must therefore be inserted via `escapeHtml` or `textContent` (never raw HTML), and `*trigger*` emphasis is rendered by constructing `<em>` DOM nodes without HTML parsing.
- **Invite token stripped from address bar:** `?invite=<token>` is captured in memory for the current tab and removed from the URL via `history.replaceState` so it is not bookmarked or accidentally shared.
- **Single-flight 401 refresh and offline tolerance:** Concurrent `401` responses share one refresh request. A server rejection resolves `false` and shows sign-in; a network failure rejects without signing the learner out.
- **Draft preservation across session expiry:** Leaving the studio on expiry preserves the on-screen Draft for the same `lastUserId`; signing in as a different user clears it.

## Consequences

- Security and privacy guarantees are enforced by construction in middleware, service order, and UI helpers rather than relying on caller discipline.
- Any new page accepting URL tokens or any new observability integration must preserve these boundaries.
