---
status: accepted
---

# LLM runtime and infrastructure defaults

Several runtime configuration defaults exist to counter subtle library behaviors or infrastructure constraints.

## Decisions

- **LLM temperature and parameter dropping:** Both `generator` and `critic` deployments set `temperature=1.0` alongside `LLM_REASONING_EFFORT` and enable `litellm.drop_params = True`. Reasoning models reject any temperature other than `1.0` unless effort is `"none"`, and non-reasoning models ignore `reasoning_effort`. There is intentionally no configurable temperature setting because LiteLLM would silently drop unsupported values.
- **Explicit `start_tls` for SMTP:** `aiosmtplib.send` always receives an explicit boolean `start_tls=(SMTP_SECURITY == "starttls")` and `use_tls=(SMTP_SECURITY == "tls")`. Leaving `start_tls=None` causes `aiosmtplib` to opportunistically upgrade whenever the server advertises STARTTLS, which would violate `SMTP_SECURITY="none"` (used for local Mailpit).
- **Per-instance database pool limits (D13):** `DB_POOL_SIZE` defaults to `5` and `DB_MAX_OVERFLOW` defaults to `0`. Two applications share one `db-f1-micro` (~25 connections) with up to two instances each, so capping each instance at 5 connections prevents connection exhaustion.
- **Readiness probe timeout:** `/health/ready` enforces a 2-second timeout (`_CHECK_TIMEOUT_SECONDS = 2.0`) on Postgres and Valkey checks so a hung dependency fails the probe quickly rather than stalling it.
- **Cache key versioning:** Analysis cache keys include `ANALYZER_VERSION` so bumping the analyzer never serves or records Cards produced by an older prompt, model, or evaluator loop.
- **Expand-only schema migrations and FK naming:** Production runs `alembic upgrade head` while the previous revision still serves traffic, so new columns (`invites.used_at`, `writing_tasks.task_length`, etc.) are added as nullable and `invites.created_by` is nullable to allow CLI bootstrap invites before any admin exists. Explicit foreign-key names (such as `drafts_writing_task_id_fkey`) match Postgres's default `create_all` naming so Alembic migrations and test-suite metadata creation stay consistent.
- **Upstash TLS verification:** Valkey/Redis TLS connections must keep `ssl_cert_reqs="required"` because Upstash serves publicly trusted certificates.

## Consequences

- Changing LLM providers or models requires checking both `ANALYZER_VERSION` and LiteLLM's bundled cost map.
- Increasing `DB_POOL_SIZE` or `DB_MAX_OVERFLOW` requires verifying connection headroom on the shared Postgres instance.
