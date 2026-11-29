# Satzwerk — Agent Guidelines

Satzwerk is a closed-loop writing-production trainer for German and French learners (CEFR A1–B2). A learner writes a draft, gets graduated feedback, revises until the draft is clean, and their recurring errors go into a ledger that shapes their next writing task. The product trains **procedural** grammar (producing the structure while writing) rather than **declarative** grammar (knowing the rule). Every change should protect the learner's **retrieval effort**: the learner works out the fix, and the tool only gives as much help as they ask for.

## Pedagogical invariants

These rules are the product. A change that breaks one is a regression, even if every test passes.

1. **The 5-rung ladder escalates one rung at a time, only when the learner asks.** Each rung maps to one field:
   | Rung | Field | Source |
   | :--- | :--- | :--- |
   | L1 Locate | `sentence_index: int` | Computed in Python (`src/ai/utils.py`), never by the LLM |
   | L2 Underline | `quote: str` | Must be a verbatim substring of the draft |
   | L3 Category | `pattern_code: PatternCode` | A strict enum value from `src/ai/constants.py` |
   | L4 Rule hint | `explanation: str` | English text about the mechanism, never the answer |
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

## Analysis pipeline

`AIService.analyze_draft` (`src/ai/service.py`) runs this sequence:

1. **Cache lookup** in Valkey at `ai:draft:{language}:{cefr_level}:{sha256(draft.strip())}` (TTL 24 h). A cache hit skips the graph, but ledger updates still run.
2. **LangGraph loop** (`src/ai/graph.py`): `generator → deterministic_evaluator → semantic_evaluator → END`. When either evaluator fails a check, its critique goes back to `generator`, until `AI_MAX_ITERATIONS` is reached.
   - `deterministic_evaluator` (`src/ai/nodes.py`) is pure Python and uses no tokens. It runs four checks per card: verbatim quote, leak (`correction.lower() in explanation.lower()`), no-op, and that the pattern code matches the draft's language. Run cheap checks here first, then spend critic calls.
   - `semantic_evaluator` calls a second model (`CRITIC_LLM_MODEL`, temperature 0) to check three things: hypothesis-marker coverage, accuracy of the L3 code, and that cards aren't stylistic false positives.
   - If the loop runs out of iterations without a valid result, the service raises `CardGenerationFailedException` (HTTP 422). Valid analyses are written to the cache.
3. **Ledger update** (only when a user is attached):
   - On a first submission (`is_revision=False`), `record_user_error` upserts per-pattern counts with `INSERT … ON CONFLICT (uq_user_pattern) DO UPDATE`.
   - On a revision (`is_revision=True`), `heal_user_errors` decrements each code in `repaired_patterns` that no longer appears in the new cards, and deletes rows whose count drops to ≤ 0. A revision never adds counts.
4. **Enrichment:** each card becomes an `EnrichedGermanCard` with its `sentence_index`. Despite the name, this class is used for French as well.

Weakness ranking (`get_top_weaknesses`) leaves out codes from the other language and codes with `treatable == False` (`WORTW`, `SONST`, `FR-LEX`, `FR-AUTRE`). It doubles the score of a pattern whose CEFR level is at or below the learner's level, then returns the top 3. `generate_writing_prompt` feeds those codes into a playful 1–2 sentence English scenario that requires the target structures.

LLM access goes through one `litellm.Router` (`src/ai/llm.py`) with two deployments, `generator` and `critic`. A model name without a provider prefix gets `openai/` prepended. `litellm.drop_params = True` is set globally.

## Auth and access

- Every `/ai/*` data endpoint requires a valid access JWT (`CurrentUser`). Only `/ai/demo` and `/health` are open. `OptionalCurrentUser` still exists in `src/auth/dependencies.py` but no route uses it.
- `users.role` is either `"user"` or `"admin"`. `CurrentAdmin` protects `POST /auth/invites` and `DELETE /auth/invites/{id}`. Invite tokens are stored only as SHA-256 hashes, and the plaintext token is returned once, when the invite is created.
- The first admin is created from a trusted shell, never through the API: `uv run python -m src.auth.cli bootstrap-admin <email>`. This only works for an existing, verified account, and only while no admin exists.
- Valkey key namespaces: `email_verification:{user_id}`, `resend_lock:{user_id}`, `password_reset:{token}`, `ai:draft:…`.

## Commands

| Task | Command |
| :--- | :--- |
| Install deps | `make sync` |
| Start Postgres, Valkey, Mailpit, Jaeger | `make up` |
| Apply migrations | `make upgrade` |
| New migration | `make migrate m="describe change"` |
| Dev server | `make dev` |
| Tests | `uv run pytest` |
| Type check | `uv run pyright src/` |
| Lint / format | `make lint` / `make format` |
| LangGraph Studio | `uv run langgraph dev` (uses `langgraph.json`) |

Before finishing a change, run `uv run pyright src/`, `uv run pytest` and `make lint`. All three must come back clean.

## Gotchas

- **Run pyright through `uv run`.** A bare `.venv/bin/pyright` can't find the virtualenv, so it reports dozens of false `reportMissingImports` / `reportInvalidTypeForm` errors.
- **Tests need live services.** Any test that uses the `client`, `db_session`, `verified_user` or `unverified_user` fixture creates and drops every table in `TEST_DATABASE_URL` (`satzwerk_test`, created by `init.sql`) and flushes Valkey. Pure unit tests in `tests/ai/test_nodes.py` skip that setup. Tests patch `AIService` methods and the structured LLMs with `AsyncMock`, so they never call a real model.
- **Schema changes need an Alembic migration** in `migrations/versions/`. The test suite builds tables from `Base.metadata`, so tests pass even when no migration exists. `migrations/env.py` reads `settings.DATABASE_URL`, and the URL in `alembic.ini` is a placeholder.
- **Port mapping:** Postgres runs on host port `5433`. Compose maps Mailpit's SMTP to host port `1026`, which matches the `SMTP_PORT` default. Mailpit's web UI is on `8025` and Jaeger's on `16686`.
- **`src/health.py`** defines `/health/live` and `/health/ready`, but `main.py` doesn't mount that router. Only the inline `GET /health` is live.
- **The demo UI** is one HTML/Tailwind string in `src/ai/demo_html.py`, served by `GET /ai/demo`. Its JavaScript calls `/ai/analyze-draft`, `/ai/writing_prompt` and `/ai/weaknesses` with whatever token the learner pastes in.

## Conventions

- Python ≥ 3.12 with modern syntax (`str | None`). Pyright must report 0 errors and 0 warnings.
- **Structured-output models** (`Analysis`, `SemanticEvaluation`, `WritingPromptResponse`): declare every field as required (`Field(...)`, no `default_factory`), because OpenAI Structured Outputs rejects schemas with optional properties. Put evidence fields before verdict fields (`critiques` before `is_valid`) so the model reasons before it commits to the boolean.
- **Adding a pattern code** means adding a `PatternCode` member and a full `TAXONOMY` entry (`language`, `name`, `group`, `stage`, `cefr`, `treatable`, `hint`). The prompts pick it up automatically through `taxonomy_prompt_block`.
- **Adding a language** touches `Language`, `LANGUAGE_NAMES`, its codes and their `TAXONOMY` entries, plus `_LANGUAGE_SPECIFIC_RULES` and `_LANGUAGE_HYPOTHESIS_EXAMPLES` in `src/ai/prompts.py`.
- Configuration lives in `Settings` (`src/config.py`). Secrets go in `.env`, which is git-ignored. Never commit keys.
- Domain errors subclass `AppException` (`src/exceptions.py`). The global handler renders them as `{"error": "domain_error", "message": …, "field"?: …}`.
