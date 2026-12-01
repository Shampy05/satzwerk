# Satzwerk — Agent Guidelines

Satzwerk is a closed-loop writing-production trainer for German and French learners (CEFR A1–B2). A learner writes a draft, gets graduated feedback, revises until the draft is clean, and their recurring errors go into a ledger that shapes their next writing task. The product trains **procedural** grammar (producing the structure while writing) rather than **declarative** grammar (knowing the rule). Every change should protect the learner's **retrieval effort**: the learner works out the fix, and the tool only gives as much help as they ask for.

Domain terms (Draft, Submission, Revision, Error, Card, Pattern, Repair, …) are defined in `GLOSSARY.md`. Use them in code, docs and prompts. Decisions that are hard to reverse live in `docs/adr/`. Before changing Writing Tasks, Weakness ranking, Completion, or anything that measures learner progress, read `docs/learning-plan.md`, the agreed (not yet built) design for carryover, Target outcomes and retention.

## Pedagogical invariants

These rules are the product. A change that breaks one is a regression, even if every test passes.

1. **The 5-rung ladder opens at L2 (which shows L1 too), then escalates one rung at a time, only when the learner asks.** Each rung maps to one field:
   | Rung | Field | Source |
   | :--- | :--- | :--- |
   | L1 Locate | `sentence_index: int` | Computed in Python (`src/ai/utils.py`), never by the LLM |
   | L2 Underline | `quote: str` | Must be a verbatim substring of the draft |
   | L3 Category | `pattern_code: PatternCode` | A strict enum value from `src/ai/constants.py` |
   | L4 Explanation | `explanation: str` | English text about the mechanism, never the answer |
   | L5 Rewrite | `correction: str` | The target form |
2. **L4 never contains L5.** An explanation that states or paraphrases the correction turns retrieval into passive reading.
3. **L2 is verbatim.** LLMs quietly "fix" umlauts, accents, casing and punctuation inside quotes. If a quote isn't verbatim, L1 lookup and UI underlining both fail.
4. **No identity corrections:** `quote.strip() != correction.strip()`.
5. **L1 is deterministic.** `locate_sentence` derives `sentence_index` after the quote has been validated. LLMs miscount 0-indexed sentences.
6. **`pattern_code` is always a `PatternCode` member that belongs to the draft's language.** A free-form string or a code from the other language breaks the longitudinal counts in the Error Ledger.
7. **Feedback comes only after submission.** Live as-you-type correction removes the retrieval effort the product depends on.
8. **`stage` and `cefr` mean different things in `PatternMetadata`:**
   - `stage` (3–5) is set only for codes about moving syntactic constituents. German follows Pienemann's Processability Theory (1998): `WO-SEP`, `WO-KLAM` (3), `WO-V2` (4), `WO-VF`, `PRO-REL` (5). French: `FR-NEG` (3), `FR-CLIT` (4), `FR-REL` (5). Every other code keeps `stage: None`.
   - `cefr` (A1–B2) is required on every code. German levels are based on *Profile deutsch* and the MERLIN/Falko learner corpora; the French codes follow the Bartning & Schlyter stages and CEFR.
9. **Inline `?word?` markers are learner hypotheses.** An incorrect hypothesis gets an error card. A correct one goes into `confirmed_hypotheses` and gets no card. `split_sentences` masks the markers so they don't split sentences.
10. **A Vocabulary gap gets one word-choice Card, and no other Card depends on its gender or form.** A word written in another language gets exactly one `WORTW` / `FR-LEX` Card (`WORD_CHOICE_CODE`), whose L5 gives the word. A Card on the article or ending in front of it (e.g. ART-GEN on `deine parrot`) is a false Card that corrupts the ledger. Loanwords in a standard dictionary of the language and proper names are never gaps (learning plan L25).
11. **Target patterns are chosen in Python, never by the LLM.** Carryover is measured on them, so the model only writes the text around codes it is given (L24).

## Analysis pipeline

`AIService.analyze_text` (`src/ai/service.py`) turns one Submission's text into validated Cards. It never touches the ledger or stored Drafts:

1. **Cache lookup** in Valkey at `ai:draft:v{ANALYZER_VERSION}:{language}:{cefr_level}:{sha256(text.strip())}` (TTL 24 h). A cache hit skips the graph. The version is in the key so that after a bump, Cards from the old Analyzer are never served or recorded under the new version.
2. **LangGraph loop** (`src/ai/graph.py`): `generator → deterministic_evaluator → semantic_evaluator → END`. When either evaluator fails a check, its critique goes back to `generator`, until `AI_MAX_ITERATIONS` is reached.
   - `deterministic_evaluator` (`src/ai/nodes.py`) is pure Python and uses no tokens. It runs four checks per card: verbatim quote, leak (`correction.lower() in explanation.lower()`), no-op, and that the pattern code matches the draft's language. A fifth check (`hypothesis`) covers the whole analysis: every confirmed hypothesis must be the inside of a `?…?` marker in the draft (`hypothesis_markers`, whitespace collapsed), and must not overlap any Card's quote. A sixth (`gap`, invariant 10) rejects any Card whose quote contains a word-choice Card's quote but whose correction rewrites it (`deine parrot → dein Papagei` next to `parrot → Papagei`, or a second word-choice Card for the same gap). Run cheap checks here first, then spend critic calls.
   - `semantic_evaluator` calls a second model (`CRITIC_LLM_MODEL`) to check three things: hypothesis-marker coverage, accuracy of the L3 code, and that cards aren't stylistic false positives.
   - If the loop runs out of iterations without a valid result, the service raises `CardGenerationFailedException` (HTTP 422). Valid analyses are written to the cache.

## Drafts and the Error Ledger

The server owns each Draft's history (`src/ai/drafts.py`, [ADR 0001](docs/adr/0001-server-owned-draft-history.md)). The client never says what it repaired, and a change that lets it do so again is a regression.

- **Endpoints:**
  - `POST /ai/drafts` is the First submission. It creates the Draft and fixes its language and CEFR level. An optional `writing_task_id` links the Writing Task it answers (see below).
  - `POST /ai/drafts/{id}/submissions` is a Revision. It returns 409 once the Draft is Completed.
  - `POST /ai/drafts/{id}/cards/{card_id}/correction` serves L5.
  - `GET /ai/streak` returns the Streak (see *Practice days* below).

  Submission responses carry **L1–L4 only**. Someone else's Draft returns 404.
- **Storage:** `drafts`, `submissions` and `draft_cards` (`src/ai/models.py`). The Draft text is never stored, only its Cards. `sentence_index` is computed with `locate_sentence` when a Card is stored.
- **First submission:** `record_user_error` adds every Card's pattern with `INSERT … ON CONFLICT (uq_user_pattern) DO UPDATE`. Only First-submission Errors ever enter the ledger.
- **Carryover** ([ADR 0002](docs/adr/0002-carryover-from-target-outcomes.md)): every First submission, including a clean one or one served from the cache, adds one `first_submission_stats` row in the same transaction. The row holds user, language, CEFR level, `submitted_at`, `word_count` (`count_words` in `src/ai/utils.py`), `error_counts` (`{code: n}` over every Card, untreatable codes included; filter when reading) and `answers_writing_task`. Weeks are derived from `submitted_at` when reading. Nothing reads these rows yet (Progress view L7, ranking L11). Rules:
  - Carryover rows contain only ids, codes, counts and the Analyzer version, never text.
  - Carryover is recorded from First submissions only.
  - Carryover rows have no foreign key to `drafts`, so `purge-drafts` leaves them alone. They cascade only from `users`.
  - Bump `ANALYZER_VERSION` (`src/ai/constants.py`) whenever a prompt, a model or the evaluator loop changes which Cards are produced, and whenever `count_words` changes.
- **Practice days** (`src/ai/practice.py`, learning plan L13): every Revision, and a First submission with no Cards (it Completes the Draft), records the UTC day in `practice_days`, keyed on user, day and language, with `ON CONFLICT DO NOTHING`, in the Submission's transaction. A First submission with Cards, a rejected Revision and a reveal record nothing. `compute_streak` counts consecutive ISO weeks (Monday to Sunday) with at least 3 distinct days in any language, ending last week, plus 1 if this week already qualifies, so the week in progress never breaks the Streak. Like carryover rows, Practice days have no foreign key to `drafts`, so `purge-drafts` leaves them alone and only `users` cascades to them.
- **Revision:** `compute_repair_credits` gives, per pattern, `max(0, fixed − forfeits)`, where `fixed = first_count − latest_count`. `Draft.repair_credits` stores what was already credited, and each Revision applies only the difference. A gain calls `remove_user_errors` (rows at ≤ 0 are deleted). A loss, meaning the Error came back, calls `record_user_error` again. So a Revision can raise counts again, but never above what its First submission recorded.
- **Forfeits:** a revealed Correction forfeits a Repair only once its Error is gone from the latest Submission. The same Error means the same pattern and one quote containing the other (`same_error`), because the LLM often re-quotes an Error with a different span. Corrections can only be revealed on Cards of an open Draft's latest Submission. A reveal changes nothing in the ledger by itself.
- **Concurrency:** the LLM loop runs without a lock. Writing a Revision or a reveal takes `SELECT … FOR UPDATE` on the Draft row and re-checks that it is still open.
- **Writing Tasks** (`src/ai/writing_tasks.py`): `POST /ai/writing-tasks` takes an optional `length` (`short`, the default, `medium` or `long`: the Task length), generates a task and stores it in `writing_tasks`: scenario, Target patterns, `task_length`, `requirements` (one `{pattern_code, text}` per Target pattern) and `word_bank` (4–6 `{lemma, english}`). Tasks stored before these columns existed have null in all three. A First submission may link one with `writing_task_id`. `check_answerable` runs before the LLM call: a task that is missing or belongs to someone else returns 404, and one whose language or CEFR level differs from the Draft's returns 409. Any number of Drafts may answer one task, for example after a restart. This is **storage only**: nothing yet checks whether a Draft produced its Target patterns (planned in `docs/learning-plan.md`, ADR 0003).
- **Retention:** `uv run python -m src.ai.cli purge-drafts` deletes Drafts whose last Submission is older than `DRAFT_RETENTION_DAYS` (30). Their Submissions and Cards go with them through `ON DELETE CASCADE`. The same run deletes Writing Tasks created before that cutoff that no remaining Draft answers. `drafts.writing_task_id` is `ON DELETE SET NULL`, so a task is never what deletes a Draft. Carryover rows and Practice days are never purged. Production runs it on a schedule.

Weakness ranking (`get_top_weaknesses`) leaves out codes from the other language and codes with `treatable == False` (`WORTW`, `SONST`, `FR-LEX`, `FR-AUTRE`). It doubles the score of a pattern whose CEFR level is at or below the learner's level, then returns the top 3.

`WritingTaskService.create` picks the **two** Target patterns with `fill_target_patterns`: the top 2 Weaknesses, with any empty slot filled at random from treatable codes of the language at or below the learner's level (a stopgap until the Review pattern, L10). The generator then writes an everyday scenario, one Requirement per Target pattern, and the Word bank in dictionary form (prompt rules in `get_writing_task_system_prompt`, learning plan L20–L23). The model never sees the taxonomy. `task_problems` rejects a task whose Requirement codes don't match the Target patterns exactly (`requirements`), whose Word bank isn't 4–6 entries (`word_bank`), with an empty field (`empty`), with a Word bank lemma or `*trigger*` that shows a Target pattern's form (`leak`: *sich*/*se* for reflexive Targets, a governed preposition for PREP-W/FR-INF, an article in a gender Target's trigger), or with grammar terms in a Requirement (`jargon`). A rejected task is regenerated with the critique, up to `MAX_GENERATIONS` (3) in all, and then `WritingTaskGenerationFailedException` (422) is raised. Its structured output is `schema.WritingTask`, and the stored row is `models.WritingTask`. Writing Task prompts don't produce Cards, so changing them doesn't bump `ANALYZER_VERSION`.

LLM access goes through one `litellm.Router` (`src/ai/llm.py`) with two deployments, `generator` and `critic`. A model name without a provider prefix gets `openai/` prepended. `litellm.drop_params = True` is set globally.

Both deployments default to `gpt-6-luna`, with temperature 1 and `LLM_REASONING_EFFORT` (default `low`). There is deliberately no temperature setting: a reasoning model accepts other temperatures only at effort `none`, and `drop_params` drops them **silently**. Cost is priced from the model map bundled with the pinned LiteLLM (`LITELLM_LOCAL_MODEL_COST_MAP=True` in the `Dockerfile`, so boot never downloads one). Before switching models, check that the bundled map prices the new model; otherwise `satzwerk.llm.cost` records nothing and the spend alert goes blind. A model change also bumps `ANALYZER_VERSION`.

## Auth and access

- Every `/ai/*` data endpoint requires a valid access JWT (`CurrentUser`). Only `/ai/demo` and `/health` (plus `/health/live`, `/health/ready`) are open. `OptionalCurrentUser` still exists in `src/auth/dependencies.py` but no route uses it.
- `users.role` is either `"user"` or `"admin"`. `CurrentAdmin` protects `POST /auth/invites` and `DELETE /auth/invites/{id}`. Invite tokens are stored only as SHA-256 hashes, and the plaintext token (and its `/ai/demo?invite=` link) is returned once, when the invite is created.
- **Registration is invite-only** (D1). `register_user` calls `claim_invite` first, so without a valid Invite nobody learns which accounts exist. It locks the Invite row (`FOR UPDATE`), rejects it with 403 (`field: "invite_token"`) if it is unknown, revoked, expired, already used or for another email (compared case-insensitively, never echoed back), and sets `used_at` in the transaction that creates the User.
- The first admin is created from a trusted shell, never through the API: `uv run python -m src.auth.cli create-invite <email>` prints a sign-up link (the Invite has `created_by = NULL`), then `bootstrap-admin <email>` promotes the verified account. `bootstrap-admin` only works while no admin exists.
- Valkey key namespaces: `email_verification:{user_id}`, `resend_lock:{user_id}`, `password_reset:{token}`, `ai:draft:…`.

## Observability

All three signals go through OpenTelemetry (`src/observability.py`) to one OTLP endpoint. Errors go to Sentry. Nothing exports unless `OTEL_EXPORTER_OTLP_ENDPOINT` (or the traces-only variable) or `SENTRY_DSN` is set.

- **Traces:** FastAPI, httpx and SQLAlchemy are auto-instrumented. `ai.analyze_draft` wraps one `ai.node.*` span per LangGraph node. LangSmith runs carry `metadata.otel_trace_id`, so a LangSmith run and its OTel trace can be joined.
- **Metrics:** domain instruments live in `src/ai/metrics.py`: `satzwerk.evaluator.rejections{check}`, `satzwerk.analysis.iterations`, `satzwerk.analysis.failures`, `satzwerk.cache.lookups{result}`, `satzwerk.writing_task.rejections{check}` (`requirements`, `word_bank`, `empty`, `leak`, `jargon`), `satzwerk.llm.cost` (USD from LiteLLM's `response_cost`, per deployment; unpriced models are not counted), and `gen_ai.client.*` per Router deployment (fed by the `LLMMetricsLogger` LiteLLM callback). HTTP metrics use the stable semconv (`http.server.request.duration`). **Attributes must be low-cardinality and non-personal:** never a user id, draft, quote or correction. When you add an evaluator check, give it a `check` label so it shows up on the rejection panel.
- **Logs:** use `structlog.get_logger(__name__)` and log **events** (`log.info("analysis.completed", iterations=n)`), never `print()`. `src/logging_config.py` renders JSON (console in development), adds `trace_id` and `span_id`, and routes uvicorn and LiteLLM through the same formatter. Field names must not collide with `LogRecord` attributes (`name`, `msg`, `args`, `module`, ...). **Never log draft text, quotes, corrections, emails or tokens.**
- **Errors:** Sentry captures unhandled 5xx errors automatically, and `CardGenerationFailedException` and `WritingTaskGenerationFailedException` explicitly (both are 422s, but they mean an LLM loop failed). Ordinary `AppException` 4xx errors stay out. `data_collection` and `_scrub_event` keep request bodies, user info, frame locals and gen-AI prompts out of events.
- **Grafana:** `observability/grafana/` is mounted into the lgtm container. It holds the "Satzwerk overview" dashboard and four alert rules (draft-submission p95 > 15 s, 5xx ratio > 2 %, card-generation failure ratio > 10 %, LLM spend > $5 per rolling 24 h). `notifications.yaml` emails alerts to `GRAFANA_ALERT_EMAIL` (from `.env`, so the address stays out of git). Locally that mail goes to Mailpit. Edit the files, not the UI, so changes survive a restart.
- **Production:** the deployed API sends OTLP to Grafana Cloud, using `OTEL_EXPORTER_OTLP_ENDPOINT` and `OTEL_EXPORTER_OTLP_HEADERS`. `scripts/grafana_cloud_push.py` pushes the same `observability/grafana/` files to the stack through its HTTP API, swapping the datasource uids from `prometheus`/`loki` to `grafanacloud-prom`/`grafanacloud-logs`. Re-run it after editing those files. Dashboard queries must use only the `prometheus` and `loki` datasource uids so the swap keeps working.

## Commands

| Task | Command |
| :--- | :--- |
| Install deps | `make sync` |
| Start Postgres, Valkey, Mailpit, Grafana LGTM | `make up` |
| Apply migrations | `make upgrade` |
| New migration | `make migrate m="describe change"` |
| Dev server | `make dev` |
| Tests | `uv run pytest` |
| Type check | `uv run pyright src/` |
| Lint / format | `make lint` / `make format` |
| Compile the demo page CSS | `make css` (downloads the pinned Tailwind CLI into `.bin/` once) |
| LangGraph Studio | `uv run langgraph dev` (uses `langgraph.json`) |

Before finishing a change, run `uv run pyright src/`, `uv run pytest` and `make lint`. All three must come back clean.

## Gotchas

- **Run pyright through `uv run`.** A bare `.venv/bin/pyright` can't find the virtualenv, so it reports dozens of false `reportMissingImports` / `reportInvalidTypeForm` errors.
- **Tests need live services.** Any test that uses the `client`, `db_session`, `verified_user` or `unverified_user` fixture creates and drops every table in `TEST_DATABASE_URL` (`satzwerk_test`, created by `init.sql`) and flushes Valkey. Pure unit tests in `tests/ai/test_nodes.py` skip that setup. Tests patch `AIService` methods and the structured LLMs with `AsyncMock`, so they never call a real model.
- **Schema changes need an Alembic migration** in `migrations/versions/`. The test suite builds tables from `Base.metadata`, so tests pass even when no migration exists. `migrations/env.py` reads `settings.DATABASE_URL`, and the URL in `alembic.ini` is a placeholder.
- **Migrations are expand/contract.** Production runs `alembic upgrade head` while the previous revision still serves traffic, so every migration must work with both the previous and the new code. Add columns as nullable or with a server default. Never drop or rename anything the previous revision uses: stop using it in one deploy, and drop it in a later one. Roll back by shifting Cloud Run traffic to the previous revision, then fix forward. Never run `downgrade()` in production.
- **Production behaviour comes from `Settings`.** `TEST_DATABASE_URL` is optional, and tests that need the database fail until it is set. Email links start at `PUBLIC_BASE_URL`, and the reset link opens the API-served page at `GET /auth/reset-password`. `SMTP_SECURITY` is `none` (Mailpit), `starttls` or `tls`. With `ENVIRONMENT=production`, LangSmith tracing is forced off (traces hold full Drafts) unless `LANGSMITH_ALLOW_IN_PRODUCTION=true`. `/health/ready` returns 503 unless Postgres and Valkey both answer within 2 s.
- **The image trusts proxy headers from any peer** (`FORWARDED_ALLOW_IPS="*"` in the `Dockerfile`), because on Cloud Run every request arrives from Google's front end. uvicorn's `--proxy-headers` alone does nothing there, since by default it trusts only `127.0.0.1`. The same image runs the migrate job, so it ships `alembic.ini` and `migrations/`.
- **Port mapping:** Postgres runs on host port `5433`. Compose maps Mailpit's SMTP to host port `1026`, which matches the `SMTP_PORT` default. Mailpit's web UI is on `8025`. Grafana (`grafana/otel-lgtm`: Tempo, Prometheus, Loki) is on `3000` (admin/admin) and receives OTLP on `4317`/`4318`.
- **Tests never export telemetry.** `tests/conftest.py` blanks the OTLP endpoints and `SENTRY_DSN` before the app is imported. Keep it that way, or every test run ships spans to whatever `.env` points at.
- **`SQLAlchemyInstrumentor` uses `skip_dep_check=True`** because 0.66b0 declares `sqlalchemy < 2.1` and otherwise silently instruments nothing. Remove the flag once a release supports 2.1.
- **The demo UI** is one HTML/Tailwind string in `src/ai/demo_html.py`, served by `GET /ai/demo` (same-origin, no CORS: D32). Its Tailwind CSS is compiled ahead of time ([ADR 0007](docs/adr/0007-compiled-css-for-the-demo-page.md)): after editing `demo_html.py`, `web/tailwind.config.js` or `web/demo.input.css`, run `make css` and commit `src/ai/demo.css` and its `.sha256` stamp, or `test_compiled_css_is_current` fails. Tailwind is pinned at v3.4.17, so use v3 class names (`shadow-xs` generates nothing). The page loads nothing from another origin: fonts are self-hosted under `src/ai/static/fonts/` (served at `/ai/static`, cached as immutable, so rename a file whenever its bytes change), and `src/ai/demo_assets.py` sends a CSP with `connect-src 'self'` and `font-src 'self'`. Never add a third-party script, stylesheet or font. Colours come only from the DESIGN.md tokens: CSS variables on `:root` (`--lichen-grey`), also exposed as Tailwind colours (`text-lichen-grey`). Don't add Tailwind palette colours (`zinc`, `amber`, `emerald`, `rose`); the ones left in the segment tracks and the sheet are drift. It holds the sign-in screens (`#authView`: sign in, register from an `?invite=` link, verify, forgot password) and the writing studio (`#studioView`). Tokens live in `localStorage`. Every signed-in request goes through `api()`, which on a 401 refreshes once (one shared refresh for concurrent requests), retries, and shows sign-in if that fails. Log out clears the studio. A session that expires keeps the Draft for the same learner (`lastUserId`). Insert learner and Card text only through `escapeHtml` or `textContent`, because any injected script could read the tokens. The page sends the on-screen task's id with a First submission only while the selected language and level match the task's, and forgets the task when the language changes. The task card shows the scenario, the Requirements as a checklist labelled with Pattern names (no codes), and the Word bank. Model text goes in through `setEmphasisedText`, which turns `*weil*` into `<em>` without parsing HTML. The Task length switch is remembered in `localStorage` (`satzwerk.taskLength`) and only affects the next task. UI wording follows `GLOSSARY.md`: "Writing Task", "New Writing Task", "Revision n".

## Conventions

- Python ≥ 3.12 with modern syntax (`str | None`). Pyright must report 0 errors and 0 warnings.
- **Structured-output models** (`Analysis`, `SemanticEvaluation`, `WritingTask`): declare every field as required (`Field(...)`, no `default_factory`), because OpenAI Structured Outputs rejects schemas with optional properties. Put evidence fields before verdict fields (`critiques` before `is_valid`) so the model reasons before it commits to the boolean.
- **Adding a pattern code** means adding a `PatternCode` member and a full `TAXONOMY` entry (`language`, `name`, `group`, `stage`, `cefr`, `treatable`, `summary`). The prompts pick it up automatically through `taxonomy_prompt_block`.
- **Adding a language** touches `Language`, `LANGUAGE_NAMES`, its codes and their `TAXONOMY` entries, its `WORD_CHOICE_CODE` entry, plus `_LANGUAGE_SPECIFIC_RULES`, `_LANGUAGE_HYPOTHESIS_EXAMPLES`, `_LANGUAGE_LOANWORD_EXAMPLES` and `_LANGUAGE_TASK_EXAMPLES` in `src/ai/prompts.py`.
- Configuration lives in `Settings` (`src/config.py`). Secrets go in `.env`, which is git-ignored. Never commit keys.
- Domain errors subclass `AppException` (`src/exceptions.py`). The global handler renders them as `{"error": "domain_error", "message": …, "field"?: …}`.
