# Learning plan

Status: agreed design, not yet implemented. Written 2026-11-30 from a design-review session.

This plan makes Satzwerk useful for real learners, not only as a demo. The first learners are the author and their partner, both writing French at A2–B1. Other self-directed adult learners join later through the invite-only beta in [`deployment-plan.md`](deployment-plan.md). Terms are defined in [`GLOSSARY.md`](../GLOSSARY.md).

## Decision log

### Goal and scope

| # | Decision | Why |
| :--- | :--- | :--- |
| L1 | Optimise for **self-directed adult learners**, starting with two learners of French at A2–B1. Classroom features (teachers, rosters) are out of scope. | Real learners judge whether it helps. A classroom product would double the product surface. |
| L2 | **Stay a writing-production trainer.** Every feature must strengthen the loop *write → retrieve the fix → revise → targeted next Writing Task*. Flashcards are the only adjacent feature on the table, and only later. | The narrow, theory-backed scope is what sets the project apart. A chat tutor would break "feedback only after submission". |
| L3 | **Carryover is the north star:** for each Pattern, the Error rate in First submissions falls over the weeks. **Retention is the guardrail:** learners keep coming back. The Repair rate within a Draft is only a diagnostic. | A Repair shows that a learner can fix an Error once it's pointed out. It doesn't show that they learned the Pattern. |

### Measuring carryover

| # | Decision | Why |
| :--- | :--- | :--- |
| L4 | Carryover is measured on **Target patterns**. For a Draft that answers a Writing Task, a check labels each Target pattern with a **Target outcome**: `correct`, `wrong` or `avoided`. Errors per 100 words across all First submissions is a secondary signal. | Errors per 100 words can't see Avoidance: a learner who stops attempting a structure looks as if they learned it. A Writing Task gives a controlled chance to produce the structure. Counting attempts for every Pattern would need a large schema change and unreliable counting by the LLM. |
| L5 | Carryover lives in two tables that hold no text: `target_outcomes` (user, language, Pattern, week, Draft id, outcome) and `first_submission_stats` (one row per First submission: user, language, CEFR level, time, word count, Errors per Pattern, whether it answers a Writing Task). Both are recorded from **First submissions only**, have **no foreign key to `drafts`**, and are kept until the account is deleted. Weeks are derived when reading. | Cards are deleted after 30 days (ADR 0001), but carryover needs months of history. Numbers and codes alone don't reveal the learner's writing. One row per First submission never mixes Analyzer versions, and lets weeks be redefined later. |
| L6 | Every carryover row stores an **Analyzer version**, which is bumped by hand whenever prompts or models change. The Progress view marks each bump on its timeline. | A prompt change or a model migration shifts Error rates overnight, which would look like learning or like forgetting. |
| L7 | Carryover is shown to the learner in an **in-app Progress view** (one line per Pattern over the weeks). Grafana shows only anonymous aggregates, such as the overall share of `avoided` outcomes. | Metric attributes must never include a user id (`AGENTS.md`). With a handful of learners, carryover is personal progress, not a statistic. |

### The loop

| # | Decision | Why |
| :--- | :--- | :--- |
| L8 | A Draft that answers a Writing Task is Completed only when its latest Submission has **no Cards and every Target pattern is `correct`**. The Target outcome check runs on every Submission of such a Draft. A Target pattern that is `avoided` shows a **Missing target** notice. A Repair on a Target pattern counts only if the latest Submission produces that pattern correctly. Drafts written freely keep today's rules. | Otherwise, deleting the hard sentence would complete the Draft and earn a Repair (the Avoidance consequence in ADR 0001). |
| L9 | A Missing target notice names the structure the task asked for and gives no Correction. It is never a Card and never enters the Error Ledger. | Avoiding a structure isn't an Error in the text. The learner still works out how to produce it. |
| L10 | A Writing Task has **two Target patterns**: one Weakness, and one **Review pattern**. The Review pattern is the Pattern with history whose latest Target outcome is the oldest. On a cold start, rotate through treatable codes at or below the learner's CEFR level. | Three patterns in a 1–2 sentence scenario is too crowded at A2–B1. Repaired Patterns leave the ledger and would never be tested again, so carryover would be invisible. The Review pattern applies spaced retrieval to grammar. |
| L11 | Weaknesses are ranked by **Errors per 100 words in the last 4 weeks of First submissions**, still doubled for Patterns at or below the learner's CEFR level. The Error Ledger and Repairs stay as the learner's visible count of open Errors, but no longer choose tasks. | The ledger never decays, and a Repair within one Draft removes a Pattern that the learner hasn't mastered. |

### Retention

| # | Decision | Why |
| :--- | :--- | :--- |
| L12 | The app opens on the learner's **next Writing Task, already generated** from their Weaknesses and Review pattern. | Starting takes no effort. |
| L13 | A **Practice day** is a day on which the learner submitted at least one Revision or Completed a Draft. The **Streak** is the number of consecutive weeks with at least 3 Practice days. | A streak that counts any Submission rewards writing one line and closing the tab. Measuring in weeks forgives a single busy day. |
| L14 | An **opt-in weekly digest** email is sent on Monday mornings: the week's Target outcomes, the Streak, and a link to the next Writing Task. It is sent through Resend by a weekly Cloud Scheduler job, the second of three free jobs (Hansard keeps one). There are no daily nudges. | Daily "your streak is at risk" mail adds pressure and pushes toward low-effort Drafts. |

### Access

| # | Decision | Why |
| :--- | :--- | :--- |
| L15 | Register, verify, login and token refresh go into the **same API-served page** as the writing studio. The page works on a phone: a single column with large tap targets. | Learners can't be asked to call the API and paste a JWT. Keeping it same-origin preserves D32 (no CORS). A separate frontend stays in *Later*. |

### Golden set (French first)

The author builds the golden set and the eval runner. Claude reviews the labels and metric choices.

| # | Decision | Why |
| :--- | :--- | :--- |
| L16 | Golden-set Drafts are the learners' own French Drafts, **copied by hand into the repo** with the partner's consent. | The server never stores Draft text (ADR 0001). A "donate this Draft" button would break that rule. Made-up Drafts are too clean. |
| L17 | Every label gets a tier: `certain` (settled by a reference grammar, with the section cited: *Bescherelle* or *Grevisse*, plus *Le Robert* for gender), `unsure` (kept but not scored) or `out-of-scope` (style, `FR-LEX`). | Neither labeller is above B1 and no native speaker is available. Without tiers, the labellers' own mistakes become the truth. |
| L18 | **Outside check:** label about 20 items from an expert error-annotated French learner corpus blind, and record your agreement rate. Candidates (licence and access not yet verified): TCFLE-8, the KPG Learner Corpus of French, and UCLouvain's error-tagged FRIDA. An LLM may point out disagreements for review but never decides a label. | The agreement rate says how far to trust your own labels. An LLM as the truth would check the LLM against itself. |
| L19 | The gate is **Card precision** (the share of Cards that are real Errors with the right L3 code), then the leak rate, then recall. The set covers the French codes at A2–B1 and the Target outcome check. | At A2–B1, a false Card does more harm than a missed one: it teaches a wrong rule and corrupts the ledger. |

## Build order

1. **Before the first deploy** (deterministic, so none of it waits on the golden set):
   - Stage 0 of the deployment plan.
   - Sign-in and the phone layout (L15). **Done:** invite-only sign-up from an `/ai/demo?invite=` link, verification, sign-in and silent token refresh, all on the demo page.
   - `first_submission_stats` with the Analyzer version (L5, L6). **Done:** one row per First submission (clean Drafts and cache hits included), `ANALYZER_VERSION` in `src/ai/constants.py` and in the analysis cache key.
   - Practice days and the Streak (L13). **Done:** `practice_days` (one row per user, UTC day and language), `GET /ai/streak` over ISO weeks, and a badge on the demo page. Known gap, accepted for the beta: resubmitting unchanged text is still a Revision, and a cache hit makes it free, so it earns a Practice day without effort. Closing it would mean storing a hash of the previous text, too close to never storing Draft text.
   - **Open item, not yet agreed:** a way to delete an account (an endpoint, or a CLI for the beta). L5 keeps carryover until the account is deleted, and no such path exists yet. Every user-owned table already uses `ON DELETE CASCADE` from `users`.
2. **Deployment Stages 1–3.** The learners start writing on the current loop. At the same time, the author builds the golden set (L16–L19).
3. **Once the golden set passes:**
   - The Target outcome check and `target_outcomes`.
   - The Missing target notice and the Completion rule (L4, L8, L9).
   - Writing Tasks with one Weakness and one Review pattern (L10).
   - Weaknesses ranked over the 4-week window (L11).
   - Then update the definitions of Weakness, Completed draft, Target pattern and Avoidance in `GLOSSARY.md`, and the invariants in `AGENTS.md` (below).
4. **After about 4 weeks of data:**
   - The Progress view (L7).
   - The weekly digest (L14).
   - Opening the app on the next Writing Task (L12).
5. **Deployment Stages 4–5** can slot in between, whenever convenient.

## Invariants to add to `AGENTS.md` when the code lands

- A Missing target notice is never a Card and never changes the Error Ledger.
- Carryover rows (`target_outcomes`, `first_submission_stats`) contain only ids, codes, counts and the Analyzer version, never text. *(Added for `first_submission_stats`.)*
- Carryover is recorded from First submissions only. *(Added for `first_submission_stats`.)*
- Bump the Analyzer version whenever a prompt, a model or the evaluator loop changes what Cards are produced. *(Added.)*
