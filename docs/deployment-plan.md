# Deployment plan

Status: agreed design, not yet implemented. Written 2026-11-29 from a design-review session.

This is Satzwerk's first production deployment. The goal is real users at very low scale: an invite-only beta of roughly 5–50 learners. The deployment also has to work as a credential that recruiters and interviewers can inspect in this public repo. Hosting is paid from **$40/month of Google Cloud credits** (Google AI Ultra, via the Google Developer Program). The same budget must also host a second project, the Hansard RAG platform.

Work ships in stages (see [Stages](#stages)). Each stage writes its own ADRs in `docs/adr/` when it makes the decision. Learner-facing features are planned separately in [`learning-plan.md`](learning-plan.md). Its first build step (sign-in, carryover stats, Streaks) lands alongside Stage 0, before Stage 1.

## Architecture

```
                 Cloudflare DNS (satzwerk.app)
                          │  api.satzwerk.app  (Cloud Run domain mapping, no load balancer)
                          ▼
 ┌───────────── satzwerk-prod (europe-west1) ─────────────┐
 │ Cloud Run service  satzwerk-api                         │
 │   instance-based billing · 1 vCPU · 512 MiB             │──► Upstash Redis (eu-west-1, free tier,
 │   min 0 / max 2 instances · CPU boost                   │     shared with Hansard via key prefixes)
 │ Cloud Run job      satzwerk-migrate  (alembic, admin)   │──► OpenAI (LLM) · Resend (SMTP)
 │ Secret Manager     app secrets                          │──► Grafana Cloud (OTLP) · Sentry
 └───────────────┬─────────────────────────────────────────┘
                 │ built-in Cloud SQL connection (IAM-authorised Unix socket)
 ┌───────────────▼──────── pax-platform ───────────────────┐
 │ Cloud SQL Postgres 16, db-f1-micro, Enterprise edition  │
 │   public IP, zero authorised networks                   │
 │   databases: satzwerk, hansard (pgvector)               │
 │ Artifact Registry · Terraform state bucket · WIF pool   │
 │ Billing budget ($40)                                    │
 └─────────────────────────────────────────────────────────┘
 hansard-prod: same shape as satzwerk-prod (later stage)
```

Estimated monthly cost: Cloud SQL about $9.40, Cloud Run about $0 (inside the free tier), Upstash and Resend $0, Secret Manager a few cents. The domain (about $12 a year at the registrar) is the only cost not covered by credits.

## Decision log

### Scope and budget

| # | Decision | Why |
| :--- | :--- | :--- |
| D1 | Audience: real users at very low scale, plus a portfolio credential. | It drives every trade-off below: data must survive, but a few minutes of downtime is acceptable. |
| D2 | Budget: $40/month of GCP credits, shared with the Hansard RAG project under one billing account. | Credits arrive monthly and each grant lasts 12 months. |
| D3 | Product name: **Satzwerk** everywhere (domain, repo, CV). The CV line becomes "German & French". | The CV currently says "Schreibwerkstatt". A recruiter who clicks through should see one name. |
| D4 | The repo stays public. | A deployment credential is worth more when people can read it. |

### Compute and infrastructure

| # | Decision | Why |
| :--- | :--- | :--- |
| D5 | **Cloud Run**, not GKE or a VM. | Choosing the right-sized tool shows judgment. Kubernetes for one container is over-engineering. |
| D6 | **Terraform for everything**, including DNS and Upstash. | The infrastructure can be rebuilt from code. |
| D7 | Region **`europe-west1`**. Upstash in **`eu-west-1`**. | Google's cheaper pricing tier, close to UK/EU learners, and keeps data in the EU. |
| D8 | **Three GCP projects**: `pax-platform` (shared), `satzwerk-prod`, `hansard-prod`. Shared Terraform lives in a separate `platform-infra` repo. Each app's `infra/` reads platform outputs via `terraform_remote_state`. | Separates platform from app work, and makes the IAM boundaries real. Costs the same as one project. |
| D9 | Terraform `fmt -check` / `validate` / `plan` run in CI. **`apply` runs by hand.** The state bucket is bootstrapped by a one-off stack that starts on local state, then migrates into the bucket. Deletion protection is on Cloud SQL and the state bucket. | Pushes go straight to `main` with no review gate, so CI must never apply infrastructure changes. |
| D10 | **Instance-based billing**, 1 vCPU / 512 MiB, min 0 / max 2 instances, `--cpu-boost`. | Request-based billing throttles the CPU after the response. That stalls OTel exports, Sentry flushes and the LiteLLM cost callback, so the spend alert would undercount. At beta traffic this stays inside the free tier. |
| D11 | **Prod only, no staging environment.** A tagged revision that receives no traffic serves as the pre-release check. | A second database would cost $9.40/month. ADR: staging is deferred for budget reasons. |

### Data

| # | Decision | Why |
| :--- | :--- | :--- |
| D12 | **Cloud SQL db-f1-micro** (Postgres 16, `--edition=enterprise`) shared by both apps. One database and one DB user per app. `pgvector` is enabled only in `hansard`. | Managed backups and IAM for the data that matters, the Error Ledger. Memorystore would cost $23/month for a cache that only holds data that expires. |
| D13 | Explicit connection pool limits: about 5 per instance, with max 2 instances per app, against the roughly 25-connection limit on f1-micro. | Two apps share one small instance. |
| D14 | Upgrade to db-g1-small (about $25.50/month) only when Hansard measurably needs the memory, for example when an HNSW index no longer fits. Record the trigger in an ADR. | Avoids paying for capacity in advance. |
| D15 | **Upstash Redis free tier** as Valkey, one database shared by both apps through key prefixes. | Free tier allows one database. Satzwerk's keys are already namespaced. |
| D16 | Cloud SQL gets a public IP with **zero authorised networks**. Connect through Cloud Run's **built-in Cloud SQL connection**. The app's service account gets `roles/cloudsql.client` on `pax-platform`. Password auth, with the password in Secret Manager. | A private IP across projects would need a Shared VPC. IAM database auth is a later stage. |
| D17 | Daily automated backups, kept 7 days, point-in-time recovery off. **Restore procedure:** restore to a temporary instance, `pg_dump` the one database you need, load it into the live instance, delete the temporary instance. Rehearse this once and record how long it took. | Restores are per instance. Restoring in place would also roll back the other app. |

### Delivery

| # | Decision | Why |
| :--- | :--- | :--- |
| D18 | GitHub Actions on push to `main`: **check → build → push → migrate → stage → release**. | Check runs ruff, pyright and pytest against Postgres and Valkey service containers. Build tags the image with `SENTRY_RELEASE=$GITHUB_SHA` and runs a Trivy scan. Push sends it to Artifact Registry. Migrate runs the Cloud Run job. Stage deploys a `--no-traffic` tagged revision and smoke-tests its `/health/ready`. Release shifts 100% of traffic. |
| D19 | **Workload Identity Federation**, with a provider condition `repository == 'Shampy05/satzwerk' && ref == 'refs/heads/main'`. One deploy service account per app, allowed only to push images, deploy its own service and run its own job. | No JSON keys. Forks and PRs can't deploy. |
| D20 | **Expand/contract migrations.** Every migration must work with both the previous and the new revision. Never drop or rename something the previous revision uses; remove it in a later deploy. Roll back by shifting traffic, then fix forward. Never run `downgrade()` in prod. Add this rule to `AGENTS.md`. | Migrations run while the old revision still serves traffic. |
| D21 | Artifact Registry **cleanup policy**: keep the last 5 tagged images, delete untagged images after 1 day. **Trivy** in CI fails the build on fixable criticals. Pin the base image to a digest. Dependabot updates the base image and `uv.lock`. | Stays inside the 0.5 GB free tier. Avoids paid on-push scanning. |
| D22 | First admin: run the migrate job's image with the command overridden (`gcloud run jobs execute … --args=python,-m,src.auth.cli,bootstrap-admin,<email>`), authorised by your own IAM identity. Document it as a README runbook. | Keeps the "trusted shell" rule without SSH or a new endpoint. |
| D23 | Grafana dashboards and alerts stay a **manual** push (`scripts/grafana_cloud_push.py`). CI lints the dashboard JSON. | Same rule as D9: CI checks, a human applies changes to shared external config. |

### Edge, email and secrets

| # | Decision | Why |
| :--- | :--- | :--- |
| D24 | Buy `satzwerk.app` (check it's available first) at a registrar such as Cloudflare. DNS at Cloudflare, managed in Terraform. | Google Cloud Domains no longer sells domains. Cloudflare registers at cost and has a Terraform provider. |
| D25 | **Cloud Run domain mapping** for `api.satzwerk.app`, with **no load balancer**. ADR: add a load balancer only for a WAF, Cloud CDN or multi-region. | The load balancer's forwarding rule alone costs about $18/month. |
| D26 | **Resend** for transactional email (3,000/month free, SMTP on 465 and 587). SPF, DKIM and DMARC records live in Terraform. | SendGrid's free plan and SES's free tier are gone. |
| D27 | **Secret Manager** for all app secrets, mounted into Cloud Run as environment variables. | Keeps the "never commit keys" rule true in prod. |

### Operations, cost and privacy

| # | Decision | Why |
| :--- | :--- | :--- |
| D28 | Three spend guards: a **GCP billing budget** at $40 with alerts at 50/90/100% (in Terraform), a **hard monthly limit** on the OpenAI project, and the existing Grafana $5-per-24h LLM spend alert. | With credits, overspend is silent until they run out, and the endpoint is public. |
| D29 | **No continuous uptime pings.** Availability is covered by the per-deploy smoke test, the Grafana 5xx and p95 alerts on real traffic, and a billing alert on Cloud Run vCPU-seconds. | With instance-based billing, each request keeps a container alive for about 15 minutes. A 5-minute ping keeps it alive all month (about $40). Even an hourly ping goes over the free tier. |
| D30 | **LangSmith tracing off in prod.** Use it locally and with the golden set only. | Traces contain learners' full drafts, which breaks the project's own logging rule. |
| D31 | A **privacy page** listing every processor and what it receives (OpenAI, Google Cloud, Upstash, Resend, Sentry, Grafana Cloud), linked from the invite email. It also states that a Draft's Cards (quotes and corrections) are kept for 30 days after its last Submission (ADR 0001), and that a Writing Task (its scenario and the Target patterns chosen from the learner's Weaknesses) is kept for 30 days, or for as long as a Draft that answers it. It also states that carryover rows (word counts and Error counts per Pattern for each First submission, and Target outcomes, with no text; ADR 0002) are kept until the account is deleted, as are Practice days (the dates on which the learner revised or Completed a Draft, and in which language; learning plan L13). | UK GDPR applies to real UK/EU users. |
| D32 | The password-reset link uses a new `PUBLIC_BASE_URL` setting and goes to a minimal **API-served page** at `GET /auth/reset-password`. **No CORS.** | The only UI is served by the API, so everything is same-origin. Add CORS only when a separate frontend exists. |

## Stages

Each stage ends in something you can ship and show, and writes its own ADRs.

### Stage −1: Domain cleanup (this repo)

Both items break the API and need schema changes. Doing them before the first deploy avoids expand/contract (D20) and keeps real learners out of it. Terms are defined in `GLOSSARY.md`.

- **Rename to the glossary** (done, in one commit). No golden set exists yet, so the LLM-facing wording changes were not evaluated before and after.
  - `sentence` → `draft` throughout `src/ai/`: the API field, the state, and the LLM-facing text (`Sentence:` → `Draft:`, schema descriptions, critiques).
  - `GermanCard` → `Card`, `EnrichedGermanCard` → `LocatedCard`, `EnrichedAnalysis` → `LocatedAnalysis`, `GenerateCardRequest` → `AnalyzeDraftRequest`.
  - TAXONOMY `hint` → `summary` (and the demo UI's copy of it).
  - `/ai/writing_prompt` and its `/ai/writing-prompt` alias → `/ai/writing-task`, `WritingPromptResponse` → `WritingTask`, and its `prompt` field → `scenario`.
  - AGENTS.md: the Ladder opens at L2 (which includes L1), then escalates one Rung per request.
- **Server-owned Draft history** (done; [ADR 0001](adr/0001-server-owned-draft-history.md)):
  - `drafts` and stored Cards, `POST /ai/drafts`, `POST /ai/drafts/{id}/submissions`, and L5 gating.
  - Per-Error Repair accounting that follows the latest Submission.
  - 30-day retention of Cards.
  - Demo UI changes.
  - Update the ledger section of AGENTS.md.
- **Store Writing Tasks and link Drafts to them (storage only)** (done):
  - A `writing_tasks` table. `GET /ai/writing-task` became `POST /ai/writing-tasks`, because generating a task now creates a row, and it returns the task's `id`.
  - An optional `writing_task_id` on `POST /ai/drafts`, checked to belong to the same user and to match the Draft's language and CEFR level (404 / 409). Many Drafts may answer one task.
  - `purge-drafts` also deletes Writing Tasks past retention that no remaining Draft answers (D31).
  - This keeps the beta's Draft → Writing Task links, which can't be filled in afterwards. The check for whether each Target pattern was actually produced (an LLM check per Submission) is planned in [`learning-plan.md`](learning-plan.md) (ADR 0003), after the golden set.

### Stage 0: Prod-readiness (this repo)

Done. Each item has a test or an image check that failed before the fix.

- `TEST_DATABASE_URL` is optional. Without this, the production image didn't boot: `Settings` raised at import.
- `PUBLIC_BASE_URL` and the API-served reset page at `GET /auth/reset-password` replace the hardcoded `localhost:3000` link (D32). The page sends `Referrer-Policy: no-referrer` and `Cache-Control: no-store`, loads no third-party script, and drops the token from the address bar.
- `SMTP_SECURITY` (`none` / `starttls` / `tls`) replaces the hardcoded `use_tls=False`. `start_tls` is always passed explicitly, because aiosmtplib otherwise upgrades whenever the server offers STARTTLS.
- Proxy headers: the plan said to add `--proxy-headers`, but uvicorn already enables it by default and trusts only `127.0.0.1`. On Cloud Run the peer is Google's front end, so redirects kept `http://`. The image now sets `FORWARDED_ALLOW_IPS="*"`.
- The runtime image ships `migrations/` and `alembic.ini`, so the migrate job can run `alembic upgrade head`.
- `/health/ready` checks Postgres and Valkey, 2 s each, and returns 503 naming the one that failed.
- The Valkey client accepts Upstash's `rediss://` (and `valkeys://`) URL, with certificate verification. A real Upstash handshake is still a Stage 2 smoke check.
- `DB_POOL_SIZE` / `DB_MAX_OVERFLOW` default to 5 / 0 (D13).
- With `ENVIRONMENT=production`, LangSmith tracing is forced off, including when the process environment turns it on, unless `LANGSMITH_ALLOW_IN_PRODUCTION=true` (D30).
- The expand/contract rule is in `AGENTS.md` (D20).

### Stage 1: Platform (`platform-infra` repo)

- Bootstrap stack: the state bucket, then migrate state into it.
- Projects `pax-platform`, `satzwerk-prod`, `hansard-prod` linked to the credits billing account.
- Billing budget and alerts (D28).
- Artifact Registry with the cleanup policy (D21).
- WIF pool and per-repo providers (D19).
- Cloud SQL f1-micro: backups, deletion protection, zero authorised networks (D12, D16, D17).
- Upstash database (D15).
- ADRs: Cloud Run over GKE, three-project layout, shared Cloud SQL and the upgrade trigger, Upstash over Memorystore, region choice.

### Stage 2: Satzwerk infra and first deploy (`infra/` in this repo)

- Runtime and deploy service accounts with least-privilege IAM.
- `satzwerk` database and user, secrets in Secret Manager.
- Cloud Run service (D10) and `satzwerk-migrate` job.
- A `satzwerk-purge-drafts` Cloud Run job (same image, `python -m src.ai.cli purge-drafts`), triggered daily by Cloud Scheduler. The free tier covers 3 Scheduler jobs per billing account, and Hansard will share them. It enforces the 30-day retention in ADR 0001 and D31. Once the weekly digest ships (learning plan L14), a `satzwerk-weekly-digest` job uses the second Scheduler job, leaving one for Hansard.
- Manual first deploy, then bootstrap the first admin (D22).
- ADRs: instance-based billing, prod-only environment, no uptime pings.

### Stage 3: Domain and email

- Register `satzwerk.app`, set up the Cloudflare zone in Terraform, add the Cloud Run domain mapping (D24, D25).
- Resend domain with SPF, DKIM and DMARC (D26).
- ADR: no load balancer.

### Stage 4: CI/CD

- The pipeline in D18 with WIF (D19), Trivy, and the `terraform plan` job (D9).
- Dependabot.
- ADR: expand/contract migrations and rollback by traffic shift.

### Stage 5: Hardening and write-up

- Restore drill (D17), with the measured time recorded.
- Privacy page (D31).
- Push dashboards and alerts to Grafana Cloud (D23).
- README "Deployment" section: architecture diagram, pipeline, runbooks for rollback, restore and admin bootstrap.
- CV update (D3).

### Later

- **IAM database authentication** through the Cloud SQL Python Connector, so no DB passwords exist anywhere.
- **Gemini migration, gated by evaluation.** Run the golden set against Gemini models, and switch only if the answer-leak rate and critic false-rejection rate hold. The LLM would then be paid from the same credits.
- **Move the Hansard RAG project** into `hansard-prod`.
- **A staging environment**, when budget allows.
- **A separate frontend**, which also brings CORS back.
- **An httpOnly refresh-token cookie** in place of `localStorage` (L15 keeps both tokens there, so a script injected into the page could read them). It needs a cookie-reading `/auth/refresh`, CSRF protection, and a logout endpoint that clears the cookie.

## Facts to verify before relying on them

These came from research on 2026-11-29 and may change:

- Cloud Run domain mappings are a preview feature. Confirm `europe-west1` is still a supported region before Stage 3.
- Google's docs disagree on whether min-instances requires instance-based billing. This doesn't matter while min is 0.
- That GDP credits cover Cloud Run, Cloud SQL, Secret Manager and Artifact Registry (check the promotional-credit exclusion list at cloud.google.com/skus/exclusions).
- The f1-micro connection limit (about 25) and Upstash's free-tier limits (one database, 256 MB, 500K commands/month).
- Whether `satzwerk.app` is available.
