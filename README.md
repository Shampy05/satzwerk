# Satzwerk

**Satzwerk** is a closed-loop writing-production trainer for **German** and **French** learners at CEFR levels A1–B2, grounded in Second Language Acquisition (SLA) research.

Flashcards drill vocabulary recall and cloze tests check passive recognition. Satzwerk instead trains **active morphosyntactic production**: the learner writes real sentences while juggling meaning, vocabulary and grammar at once.

For a walkthrough of the browser demo and the Personal Error Ledger, see the [demo guide](docs/demo-guide.md). Contributor and agent rules are in [AGENTS.md](AGENTS.md).

---

## The problem

Learners often have **declarative knowledge** of a rule (they can pass a multiple-choice quiz) but lack the **procedural knowledge** to produce it while drafting. A B1 learner knows the finite verb goes last after *weil*, yet keeps writing verb-second order in emails. Three bottlenecks cause this:

1. **Avoidance (Schachter, 1974).** With open prompts, learners retreat to safe Subject–Verb–Object sentences, so their gaps never show.
2. **Attention overload (Sweller, 1988).** Working memory is limited. While a learner invents content and recalls words, syntax is the first thing to slip.
3. **Passive correction.** When a tool hands over the corrected sentence, the learner does no retrieval work, so nothing becomes automatic.

## The closed loop

```
┌──────────────┐   ┌──────────────┐   ┌────────────────────┐   ┌───────────────┐   ┌───────────────┐
│ 1. Task      │ → │ 2. Draft     │ → │ 3. Graduated       │ → │ 4. Revise     │ → │ 5. Error      │
│ (targeted)   │   │ (production) │   │    feedback L1–L5  │   │   until clean │   │    Ledger     │
└──────────────┘   └──────────────┘   └────────────────────┘   └───────────────┘   └───────┬───────┘
       ▲                                                                                   │
       └──────────────────────── top weaknesses shape the next task ───────────────────────┘
```

1. **Targeted task.** A short, playful scenario that requires the learner's weakest patterns, which counters avoidance.
2. **Draft.** The learner writes a full draft with no live correction. Uncertain phrases can be wrapped in question marks (`Ich gehe ?zu den? Bahnhof.`) to ask for a specific check.
3. **Graduated feedback, the 5-rung ladder.** Each card opens at L2 (which shows L1 too), and the learner reveals further help one rung at a time:
   - **L1 Locate:** which sentence contains the error (`sentence_index`)
   - **L2 Underline:** the exact verbatim words (`quote`)
   - **L3 Category:** a taxonomy badge such as `WO-VF` or `FR-AUX` (`pattern_code`)
   - **L4 Explanation:** how the rule works, without giving away the answer (`explanation`)
   - **L5 Rewrite:** the corrected form (`correction`), served only on request so the server can record the reveal
4. **Revise.** The learner resubmits as a revision until no cards remain. The server keeps each draft's history and works out the repairs itself: every first-submission error the learner fixes without revealing its correction comes off the ledger, and comes back if the error reappears. Errors that are new in a revision are never recorded ([ADR 0001](docs/adr/0001-server-owned-draft-history.md)).
5. **Error Ledger.** Counts of each learner's unrepaired errors per pattern. They are weighted toward gaps at or below the learner's CEFR level and feed back into step 1.

---

## How analysis works

The analysis engine is a LangGraph **evaluator-optimizer** loop with a two-stage gate:

```
START → generator → deterministic_evaluator ──pass──→ semantic_evaluator ──pass──→ END
            ▲                 │ fail                        │ fail
            └─────────────────┴─────── critique ────────────┘   (stops at AI_MAX_ITERATIONS)
```

1. **Generator.** An LLM (`OPENAI_LLM_MODEL`) returns an `Analysis` through structured output, limited to the `PatternCode` enum for the draft's language.
2. **Deterministic gate.** Pure Python checks that use no tokens. Each card's quote must appear verbatim in the draft, the explanation must not contain the correction, the correction must differ from the quote, and the pattern code must belong to the draft's language.
3. **Semantic critic.** A second model (`CRITIC_LLM_MODEL`, temperature 0) checks that every `?…?` hypothesis was handled, that each L3 code fits the error, and that no card flags valid text purely for style.
4. **Delivery.** Sentence indices are computed in Python. Valid analyses are cached in Valkey for 24 hours, keyed by language, level and a hash of the draft, so an identical resubmission costs no LLM calls.

---

## Error taxonomy

Each language has its own strict code set: **24 German codes** and **20 French codes**, 44 in total. Every code carries:

- **`cefr`:** the level where the structure is typically taught and acquired.
- **`stage`:** the processability stage (3–5), set only for word-order and constituent-movement codes.
- **`treatable`:** a flag based on Ferris (2002). Untreatable lexical and catch-all codes are kept out of weakness ranking.

German levels follow *Profile deutsch* (Goethe-Institut) and the MERLIN/Falko learner corpora. The German stages follow Pienemann's Processability Theory (1998). The French set follows the Bartning & Schlyter developmental stages and CEFR.

### German (`de`)

| Group | Code | CEFR | Stage | Treatable | Description |
| :--- | :--- | :---: | :---: | :---: | :--- |
| Word order | `WO-V2` | A1 | 4 | Yes | Verb-second in main clauses (*Gestern habe ich…*) |
| | `WO-SEP` | A1 | 3 | Yes | Separable-verb split (*Ich rufe dich morgen an*) |
| | `WO-KLAM` | A1 | 3 | Yes | Verbal bracket (*Satzklammer*) with auxiliaries and modals |
| | `WO-VF` | A2 | 5 | Yes | Verb-final in subordinate clauses (*weil/dass/wenn/ob*) |
| | `WO-TMP` | B1 | — | Yes | Time–manner–place adverbial order (TeKaMoLo) |
| Case | `KAS-AKK` | A1 | — | Yes | Accusative direct objects |
| | `KAS-DAT` | A2 | — | Yes | Dative objects and dative verbs (*helfen, danken*) |
| | `KAS-PREP` | A2 | — | Yes | Case after fixed-case prepositions (*mit/zu → Dat*) |
| | `KAS-2WEG` | A2 | — | Yes | Two-way prepositions (motion → Akk, location → Dat) |
| | `KAS-GEN` | B2 | — | Yes | Genitive and genitive prepositions (*wegen, trotz*) |
| Agreement | `ART-GEN` | A1 | — | Yes | Article–gender agreement |
| | `N-PL` | A1 | — | Yes | Plural formation |
| | `PRO-KAS` | A2 | — | Yes | Personal-pronoun case (*mir/mich*) |
| | `ADJ-END` | B1 | — | Yes | Adjective endings |
| | `PRO-REL` | B1 | 5 | Yes | Relative pronouns |
| Verbs | `V-KONJ` | A1 | — | Yes | Subject–verb agreement and conjugation |
| | `V-TEMP` | A2 | — | Yes | Tense choice and Perfekt auxiliary (*haben/sein*) |
| | `V-PART` | A2 | — | Yes | Participle formation |
| | `V-REFL` | A2 | — | Yes | Reflexive verbs |
| | `V-K2` | B1 | — | Yes | Konjunktiv II |
| Other | `ORTH` | A1 | — | Yes | Spelling, noun capitalization, umlauts, *ß/ss* |
| | `PREP-W` | B1 | — | Yes | Preposition choice in collocations (*warten auf*) |
| | `WORTW` | B2 | — | No | Word choice and idiomaticity |
| | `SONST` | B2 | — | No | Other |

### French (`fr`)

| Group | Code | CEFR | Stage | Treatable | Description |
| :--- | :--- | :---: | :---: | :---: | :--- |
| Agreement | `FR-GEN` | A1 | — | Yes | Noun gender and determiner agreement |
| | `FR-PL` | A1 | — | Yes | Written plural and number agreement (*les enfants, des chevaux*) |
| | `FR-ADJ` | A1 | — | Yes | Adjective agreement and placement |
| | `FR-ART` | A2 | — | Yes | Article and partitive selection |
| Verbs | `FR-CONJ` | A1 | — | Yes | Subject–verb conjugation |
| | `FR-AUX` | A2 | — | Yes | Auxiliary selection (*être* vs *avoir*) |
| | `FR-IMP` | A2 | — | Yes | Passé composé vs imparfait aspect |
| | `FR-REFL` | A2 | — | Yes | Pronominal and reflexive verbs |
| | `FR-PP` | B1 | — | Yes | Past participle formation and agreement |
| | `FR-SUBJ` | B1 | — | Yes | Subjonctif mood |
| | `FR-COND` | B1 | — | Yes | Conditionnel and *si*-clause tense sequence |
| Syntax | `FR-NEG` | A1 | 3 | Yes | Negation structure and placement |
| | `FR-PREP` | A1 | — | Yes | Prepositions and mandatory contractions (*au, du*) |
| | `FR-CEST` | A2 | — | Yes | *c'est* vs *il/elle est* |
| | `FR-CLIT` | B1 | 4 | Yes | Clitic object pronouns and ordering |
| | `FR-REL` | B1 | 5 | Yes | Relative pronouns (*qui/que/dont/où*) |
| | `FR-INF` | B1 | — | Yes | Verb + infinitive government (*à / de / Ø*) |
| Other | `FR-ORTH` | A1 | — | Yes | Accents, elision and orthography |
| | `FR-LEX` | B2 | — | No | Word choice and idiomaticity |
| | `FR-AUTRE` | B2 | — | No | Other French morphosyntax |

The source of truth is `src/ai/constants.py`.

---

## Getting started

### Prerequisites

- Python ≥ 3.12 and [uv](https://github.com/astral-sh/uv)
- Docker with Docker Compose
- An API key for each LLM provider you configure (OpenAI by default)

### Setup

```bash
make sync          # install runtime and dev dependencies into .venv
                   # create .env with the variables listed under "Environment"
make up            # Postgres, Valkey, Mailpit, Grafana LGTM (traces, metrics, logs)
make upgrade       # apply Alembic migrations
make dev           # http://localhost:8000 (docs at /docs, demo at /ai/demo)
```

`make up` starts every service in `docker-compose.yml`, including the `api` container. If you also run `make dev` on your machine, stop that container (`docker compose stop api`) or use `docker compose up -d postgres valkey mailpit lgtm` instead.

### Environment

`.env` is loaded by `Settings` in `src/config.py`. Anything without a default is required.

| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `DATABASE_URL` | — | e.g. `postgresql+asyncpg://postgres:postgres@localhost:5433/satzwerk` |
| `TEST_DATABASE_URL` | unset | Test suite only, e.g. `postgresql+asyncpg://postgres:postgres@localhost:5433/satzwerk_test`. Tests that use the database fail until it is set |
| `DB_POOL_SIZE` / `DB_MAX_OVERFLOW` | `5` / `0` | Connections per instance. Keep the total across instances and apps under the Postgres limit |
| `SECRET_KEY` | — | JWT signing key |
| `VALKEY_URL` | `valkey://localhost:6379` | OTP, rate limits, reset tokens, draft cache |
| `OPENAI_API_KEY` (or other provider keys) | — | Read directly by LiteLLM |
| `OPENAI_LLM_MODEL` | `openai/gpt-4o-mini` | Generator model. Any LiteLLM model id; a bare name gets `openai/` |
| `CRITIC_LLM_MODEL` | `openai/gpt-4o-mini` | Semantic critic. A model from a different family works best |
| `LLM_TEMPERATURE` | `1.0` | Generator temperature |
| `AI_MAX_ITERATIONS` | `3` | Most generator passes per analysis |
| `ACCESS_TOKEN_EXPIRE_MINUTES` / `REFRESH_TOKEN_EXPIRE_DAYS` | `30` / `7` | Token lifetimes |
| `SMTP_HOST` / `SMTP_PORT` | `localhost` / `1026` | Mailpit from Compose. Read mail at http://localhost:8025 |
| `SMTP_USER` / `SMTP_PASSWORD` | unset | SMTP login, if the server needs one |
| `SMTP_SECURITY` | `none` | `tls` (implicit TLS, usually port 465), `starttls` (usually 587) or `none` (Mailpit only) |
| `PUBLIC_BASE_URL` | `http://localhost:8000` | Where learners reach the API. Links in emails start here |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | unset | OTLP/HTTP base, e.g. `http://localhost:4318`. Enables traces, metrics and logs (`/v1/traces`, `/v1/metrics`, `/v1/logs`). View them in Grafana at http://localhost:3000 (admin/admin) |
| `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT` | unset | Traces-only override. If it is the only one set, its base is reused for metrics and logs |
| `OTEL_EXPORTER_OTLP_HEADERS` | unset | Auth headers for a hosted backend, e.g. Grafana Cloud's `Authorization=Basic%20<base64>` |
| `GRAFANA_ALERT_EMAIL` | `alerts@satzwerk.local` | Alert recipient. Locally Grafana's mail is caught by Mailpit (http://localhost:8025); Grafana Cloud sends real email |
| `GRAFANA_CLOUD_URL` / `GRAFANA_CLOUD_TOKEN` | unset | Only for `scripts/grafana_cloud_push.py`: your stack URL and an Admin service account token |
| `LOG_LEVEL` | `INFO` | Root log level. Logs are JSON unless `ENVIRONMENT=development` |
| `SENTRY_DSN` | unset | Enables Sentry error tracking. Request bodies, user info, frame locals and LLM prompts are never sent |
| `SENTRY_TRACES_SAMPLE_RATE` | unset | Leave unset: OTel owns tracing. Set a rate only to also send spans to Sentry |
| `SENTRY_RELEASE` | git commit (local) | Release tag on Sentry events. The image has no `.git`, so pass it at build time: `docker build --build-arg SENTRY_RELEASE=$(git rev-parse HEAD) .` |
| `LANGCHAIN_TRACING_V2` / `LANGCHAIN_API_KEY` / `LANGCHAIN_PROJECT` | `false` / — / `satzwerk` | Optional LangSmith tracing. Traces hold learners' full Drafts, so it is forced off when `ENVIRONMENT=production` |
| `LANGSMITH_ALLOW_IN_PRODUCTION` | `false` | Lets LangSmith tracing run in production anyway |

### Production

Wherever the API is deployed, set `ENVIRONMENT=production` (JSON logs, Sentry's `environment` tag, LangSmith off), `PUBLIC_BASE_URL`, `SMTP_SECURITY` and `SENTRY_DSN` (project `personal-yjy/satzwerk-api`). Build the image with `SENTRY_RELEASE` as above so each Sentry issue names the deploy that introduced it.

Production telemetry goes to **Grafana Cloud** (free tier). One-time setup:

1. Sign up at grafana.com. You get a stack at `https://<stack>.grafana.net`.
2. In the Grafana Cloud portal, open your stack's **OpenTelemetry** tile, click **Configure** and generate a token. It shows two values; set both on the deployed API:
   - `OTEL_EXPORTER_OTLP_ENDPOINT=https://otlp-gateway-prod-<region>.grafana.net/otlp`
   - `OTEL_EXPORTER_OTLP_HEADERS=Authorization=Basic%20<base64>`
3. In your stack's Grafana, go to **Administration → Users and access → Service accounts**, add one with the **Admin** role, and create a token for it.
4. Put `GRAFANA_CLOUD_URL` and `GRAFANA_CLOUD_TOKEN` in `.env`, then push the dashboard, alert rules and alert email:

   ```bash
   uv run python scripts/grafana_cloud_push.py
   ```

   Re-run it whenever you change anything in `observability/grafana/`. It finds the stack's `grafanacloud-prom` and `grafanacloud-logs` datasources itself; pass `--prometheus-uid` / `--loki-uid` if yours are named differently.

### First administrator

Registration is invite-only, and on a fresh database no admin exists to create invites. Make the first one from a trusted shell:

```bash
uv run python -m src.auth.cli create-invite you@example.com   # prints a sign-up link, once
```

Open the link, create and verify the account, then promote it:

```bash
uv run python -m src.auth.cli bootstrap-admin you@example.com
```

`bootstrap-admin` refuses to run if an admin already exists. After that, the admin invites learners with `POST /auth/invites` (or the same `create-invite` command).

### Quality checks

```bash
uv run pytest          # needs Postgres + Valkey running (integration tests use satzwerk_test)
uv run pyright src/    # strict; must report 0 errors, 0 warnings
make lint              # ruff
```

For LangGraph Studio on the analysis graph, run `uv run langgraph dev`.

---

## API

Every `/ai/*` data endpoint requires `Authorization: Bearer <access_token>`.

| Method | Endpoint | Auth | Description |
| :--- | :--- | :---: | :--- |
| `GET` | `/health`, `/health/live` | — | Liveness check |
| `GET` | `/health/ready` | — | Readiness check: Postgres (`SELECT 1`) and Valkey (`PING`), 2 s each. 503 if either fails, and the body says which |
| `GET` | `/ai/demo` | — | Browser writing studio, with sign-up (`?invite=…`), verification and sign-in |
| `POST` | `/ai/drafts` | User | First submission: creates a Draft and returns its cards (L1–L4, each with an `id`) and `confirmed_hypotheses`. Body: `text`, optional `target_level`, `language`, `writing_task_id` (the Writing Task it answers: 404 if not the learner's, 409 if its language or level differs) |
| `POST` | `/ai/drafts/{id}/submissions` | User | A revision of an open Draft. The server works out what was repaired. Body: `text`. 409 once the Draft is completed |
| `POST` | `/ai/drafts/{id}/cards/{card_id}/correction` | User | Reveal a card's correction (L5). Only for cards of the latest submission; the reveal is recorded |
| `POST` | `/ai/writing-tasks` | User | Generate and store a playful Writing Task that targets the learner's top weaknesses. Returns `id`, `language`, `cefr_level`, `scenario`, `target_patterns`. Body: optional `target_level`, `language` |
| `GET` | `/ai/weaknesses` | User | Up to 3 weighted weakness codes from the ledger. Query: `language` |
| `GET` | `/ai/streak` | User | The Streak: `streak_weeks` (consecutive ISO weeks with 3+ Practice days; the week in progress counts once it qualifies), `practice_days_this_week`, `days_needed` |
| `POST` | `/auth/register` | — | Create an account and email a 6-digit code. Needs `invite_token`: an unused, unexpired, unrevoked Invite for the same email (else 403) |
| `POST` | `/auth/verify-code` | — | Verify with `identifier` (email or username) and `code` |
| `POST` | `/auth/resend-code` | — | Resend the verification code (60 s cooldown) |
| `POST` | `/auth/login` | — | Exchange `identifier` and `password` for access and refresh tokens |
| `POST` | `/auth/refresh` | — | Get new tokens for a refresh token |
| `GET` | `/auth/me` | User | The signed-in account: `id`, `username`, `email`, `role` |
| `POST` | `/auth/forgot-password` | — | Email a reset link (always returns 200, so it doesn't reveal which accounts exist) |
| `GET` | `/auth/reset-password` | — | The page the emailed reset link opens (`?token=…`) |
| `POST` | `/auth/reset-password` | — | Set a new password with a reset token |
| `POST` | `/auth/invites` | Admin | Create an invite. The plaintext token and its sign-up `link` (`/ai/demo?invite=…`) are returned once |
| `DELETE` | `/auth/invites/{id}` | Admin | Revoke an invite |

The interactive docs at `/docs` have the full request and response schemas.

---

## Project layout

```text
src/
├── ai/            # constants (taxonomy) · schema · prompts · llm · nodes · edges · graph · metrics
│                  # utils (sentence locator) · service (cache, ledger) · router · demo_html
│                  # demo.css (compiled by `make css`) · demo_assets · static/fonts
├── auth/          # models (User, Invite, UserErrorLedger) · router · service · security
│                  # dependencies (CurrentUser, CurrentAdmin) · email · cli
├── config.py      # Settings
├── database.py    # async SQLAlchemy engine and Base
├── cache.py       # Valkey client
├── observability.py  # OTel traces/metrics/logs, Sentry, LangSmith env
├── logging_config.py # structlog JSON logs with trace ids
└── main.py        # FastAPI app
migrations/        # Alembic (async)
tests/             # unit tests (tests/ai/test_nodes.py) and integration tests
docs/              # demo guide
observability/     # Grafana dashboard, alert rules, alert email (mounted into lgtm)
scripts/           # grafana_cloud_push.py: same Grafana files, pushed to Grafana Cloud
                   # build_demo_css.py: pinned Tailwind CLI for `make css`
web/               # Tailwind config and input CSS for the demo page
```

---

## Work in progress

- **Invite-only registration.** Admins can create and revoke invites, but `/auth/register` doesn't require or use an invite yet.
- **Guest mode removed.** Analysis and prompt generation now require a login, but the demo UI still has "guest mode" copy.
