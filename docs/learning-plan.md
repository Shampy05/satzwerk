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

### Writing Tasks

Agreed 2026-12-01 after a German task ("your friend's talking parrot is a spy") had no length or scope, needed *Papagei*, *Spion* and *Geheimnis* before one sentence could be written, and led to a false ART-GEN Card on the English word *parrot*.

| # | Decision | Why |
| :--- | :--- | :--- |
| L20 | Scenarios are **everyday situations the learner could really be in, with one light twist**, not "absurd" ones. Every word the scenario forces the learner to use is common at their CEFR level or is in the Word bank. | Absurd scenarios need rare words, and the vocabulary hunt crowds out the grammar the task exists to train. |
| L21 | The learner picks a **Task length** when asking for a task: Short (2–3 sentences, the default), Medium (4–6) or Long (8–12). *(Sizes superseded by L33: lengths are now in words.)* The scenario is sized to it. It is guidance, never enforced. The studio shows a three-way switch next to "New Writing Task", remembered in `localStorage`. Changing it affects only the next task. | Without a stated length, the learner doesn't know what's expected. A small first step makes starting easy. Carryover is per 100 words, so mixed lengths don't skew it. |
| L22 | A task is a **scenario** (1–2 sentences, no grammar instructions) plus **one Requirement per Target pattern**. A Requirement says what to express and may name one target-language trigger word (*weil*, *dont*), but never where it goes in the sentence, an inflected form, a phrase or a sentence. The studio shows the Requirements as a checklist that replaces the Target-pattern chips. Each row is labelled with its Pattern name. Codes are not shown. | "A sentence that **starts** with *weil*" quietly added inversion (WO-V2) on top of WO-VF. One checklist instead of chips plus prose. A Missing target notice (L9) can later point at its Requirement. |
| L23 | A task carries a visible **Word bank** of 4–6 words in dictionary form with their English meaning: nouns always with their article (also when ART-GEN or FR-GEN is a Target pattern), and verbs as infinitives. An entry never shows a Target pattern's form: *beeilen*, not *sich beeilen*, when V-REFL is a Target, and *commencer*, not *commencer à*, when FR-INF is. The task prompt enforces this, not code. | Hover doesn't work on phones (L15). Dictionary form takes away the vocabulary hunt and leaves case, endings and verb placement to the learner. Gender can't be retrieved for a noun never seen, so it is practised on familiar nouns. |
| L24 | **Python chooses the Target patterns**, and the LLM only writes the scenario, the Requirements and the Word bank. There are two Target patterns: the top 2 Weaknesses. Any empty slot is filled at random from treatable codes of the language at or below the learner's CEFR level (a stopgap until L10). Python rejects the output if the Requirements' codes don't match the Target patterns exactly, if the Word bank doesn't have 4–6 entries, or if any field is empty. It regenerates up to 2 more times, then raises `WritingTaskGenerationFailedException` (422, reported to Sentry). | Today the stored `target_patterns` are whatever the model returns. Carryover is measured on them (L4), so they have to be chosen deterministically. Three structures don't fit in a Short task. |
| L25 | A **Vocabulary gap** (a word written in another language) gets **one word-choice Card** (WORTW or FR-LEX, untreatable). No other Card may depend on that word's gender or form. Loanwords listed in a standard dictionary of the Draft's language (*das Handy*, *le week-end*) and proper names are never gaps. A gap blocks Completion like any Card, and its L5 Correction gives the word. This changes which Cards are produced, so `ANALYZER_VERSION` goes to 2. | It reuses the Ladder as the "show me the word" path, removes false gender Cards from the Error Ledger, and never ranks vocabulary as a Weakness. |
| L26 | The studio uses glossary terms: "Writing Task" (not "Writing Prompt"), "New Writing Task" (not "New Topic"), and "Revision *n*" (not "Attempt #*n*"). | The code, the docs and the screen use one language. "Prompt" means only the instructions sent to an LLM. |
| L27 | A personal list of Vocabulary gaps to practise from is **deferred** (see *Later*). The Error Ledger already counts WORTW and FR-LEX per learner. | Practising from a list is flashcards, which L2 allows only later. |

### Writing Task variety

Agreed 2026-12-01 after noticing that the only choice a learner had was Short, Medium or Long, and that every Short task became a text message. The Goethe and DELF exams sort writing by communicative purpose and register, not by length, so the catalogue is taken from them.

| # | Decision | Why |
| :--- | :--- | :--- |
| L30 | Every Writing Task has a **Text type** from a fixed catalogue taken from the Goethe and DELF writing tasks: **Message** (informal), **Personal email** (informal), **Formal email** (formal, Sie/vous), **Story** (informal, telling about an event), **Opinion** (neutral) and **Complaint** (formal). All six are offered at every CEFR level, and the scenario is pitched to the level (an A1 Opinion is "say what you like and why"). | The exam tasks are real-world writing. Each purpose brings out different grammar (polite forms, past tenses, *weil/dass*), so variety is useful as well as less monotonous. Locking types by level would empty the picker for A1/A2. |
| L31 | The studio has **two controls**: a Text type dropdown (a native `<select>` styled like the length switch, defaulting to **Any**) next to the Task length switch. Both are remembered in `localStorage` (`satzwerk.textType`, `satzwerk.taskLength`) and affect only the next task. The hint reads "Next: Formal email · Medium, ~60 words". There is no theme control. | Short tasks keep starting easy. Seven options are too wide for a segmented track on a phone, and a native picker is the easiest to tap. A theme overlaps with the scenario. |
| L32 | With **Any**, Python picks the Text type: the one the learner has had least recently among their stored Writing Tasks in that language, with ties broken at random. The response says which type was chosen, and the task card shows it. The model never chooses the type. | Variety happens even for a learner who never touches the control. Server-side history works across devices and per learner. Purged tasks (30 days) still leave enough history for six types. |
| L33 | **Task length is in approximate words**: Short about 30 (still about 2–3 sentences, the default), Medium about 60, Long about 120. Every Text type works at every length. It is guidance, never enforced. | The exams state words, and carryover is per 100 words. 120 is the cap because a long A2–B1 Draft produces many Cards and more Degraded analyses. DELF B1/B2 lengths (160+/250+) wait until the golden set shows precision holds on long Drafts. |
| L34 | **Target patterns are chosen first and the Text type never changes them** (invariant 11). The generator fits them into the chosen type, and `task_problems` with regeneration handles awkward pairings. There is no table of which Patterns suit which types. | Carryover is measured on Target patterns, so they can't depend on a UI choice. A suitability table is upkeep without evidence it's needed. |
| L35 | Requirements are written in the voice of exam content points ("say why you can't come"); there are no separate content points. **Register lives only in the task text:** the Analyzer never sees the Writing Task, so writing *tu* in a Formal email gets no Card (mixing *tu* and *vous* within a text is still an Error). No `ANALYZER_VERSION` bump. | A second checklist that nothing checks would be noise (invariant 12). A register choice isn't a grammar Error. |
| L36 | A **live word counter** sits under the editor: "37 words · aim for about 30", in neutral colours with at most a quiet ✓ once the target is reached. It counts like `count_words` (`?…?` markers stripped). A free Draft shows only "37 words". | Learners see how close they are without being judged. It counts words and says nothing about grammar, so invariant 7 holds. |
| L37 | The task header shows an **exam tag** ("Like DELF A2 · Exercise 2") only when the Text type, CEFR level **and** Task length all match a real exam task. The mapping lives in Python, one per language (DELF for French, Goethe for German), and is checked against the official sample papers when built. The Text type is stored in a nullable `text_type` column on `writing_tasks` (older rows stay null and show no type). `task_length` keeps its three values. The Text type stays out of `first_submission_stats` for now. | The tag shows the task is relevant and quietly shows which length is exam size, without another control. A tag on a 30-word "DELF B1" opinion would mislead. Adding the type to carryover later is one nullable column. |
| L38 | **The Word bank starts collapsed** ("Word bank · 4 words"). A tap opens it, and it stays open for that task; every new task starts collapsed. Opening it is never recorded and costs nothing (unlike revealing L5). When a gender, article or adjective-ending pattern is a Target, the Word bank holds no noun of the kind that Requirement asks about, and the Requirement names a kind of thing that fits the situation (varied: clothes, furniture, food, a bag, a room). The task prompt enforces this, not code. | Help the learner didn't ask for removes retrieval effort, and a visible bank with *der Kaffee* gave away a gender Target that asked for "a drink". A live check (12 tasks, French and German) found no Requirement asking about a Word bank kind and one borderline case (furniture next to *die Lampe*). Examples of "bag or desk" were copied into 10 of 12 tasks, so the examples are varied. Hover doesn't work on phones (L23), but a tap does. |

### Off-task and unanalysable text

Agreed 2026-12-01 after a Revision on a German task about cleaning an apartment ("Ich gehe ?zu den? Bahnhof, weil ich habe keine Zeit.") was analysed like any other Draft. Nothing checks whether a Draft follows its scenario, nothing turns away text that isn't German or French, and a Revision can replace the whole text and be credited with Repairs.

| # | Decision | Why |
| :--- | :--- | :--- |
| L28 | **The scenario is scaffolding, so a Draft is never judged on whether it follows it.** Only Target outcomes count (L4, L8). An **Unanalysable submission** is turned away before any LLM call: fewer than 3 words (`count_words`, Hypothesis markers stripped), or fewer than about 10% of words on a closed list of the Draft language's function words. Words that are also English (*in, was, will, so, man, hat, also* / *a, on, son, me*) stay off the lists. It returns a 422 domain error with `field: "text"` and records nothing: no Draft, carryover row, Practice day, ledger change or Cards. A Revision that is turned away leaves the Draft open with its previous Cards. Rough text and word salad with real words in it stay analysable. No `ANALYZER_VERSION` bump. | A relevance judgment would be a fuzzy second LLM verdict, and it judges content, not grammar. Off-scenario Errors are still the learner's real Errors. Junk text, though, puts junk Cards (a WORTW for every English word) into the ledger and carryover. A function-word share is deterministic, needs no tokens or dependency, and works on 2–3 sentence Drafts, where language-ID libraries are unreliable. The threshold is a starting guess to tune against the golden set. |
| L29 | **A Repair counts only when its Pattern outcome in the latest Submission is `correct`**, on every Draft ([ADR 0009](adr/0009-repairs-require-a-correct-pattern-outcome.md)). The Target outcome check becomes a Pattern outcome check, run on a Revision only for Patterns that would gain a Repair, in one call to the `critic` deployment. An `avoided` Pattern on a free Draft earns no Repair, keeps its Error in the ledger and shows a **Removed pattern** notice, and the Draft still Completes. Only Target outcomes feed carryover and the Review pattern. | Replacing the whole text in a Revision otherwise Repairs every Error. One mechanism closes this for free Drafts and task Drafts alike. |

## Build order

1. **Before the first deploy** (deterministic, so none of it waits on the golden set):
   - Stage 0 of the deployment plan.
   - Sign-in and the phone layout (L15). **Done:** invite-only sign-up from an `/ai/demo?invite=` link, verification, sign-in and silent token refresh, all on the demo page.
   - `first_submission_stats` with the Analyzer version (L5, L6). **Done:** one row per First submission (clean Drafts and cache hits included), `ANALYZER_VERSION` in `src/ai/constants.py` and in the analysis cache key.
   - Practice days and the Streak (L13). **Done:** `practice_days` (one row per user, UTC day and language), `GET /ai/streak` over ISO weeks, and a badge on the demo page. Known gap, accepted for the beta: resubmitting unchanged text is still a Revision, and a cache hit makes it free, so it earns a Practice day without effort. Closing it would mean storing a hash of the previous text, too close to never storing Draft text.
   - Writing Task quality (L20–L26). **Done:** everyday scenarios, the Task length switch, a Requirements checklist and Word bank on the task card, Target patterns chosen in Python (`fill_target_patterns`) with deterministic checks and up to 2 regenerations, the Vocabulary gap rule in the Analyzer and critic prompts plus a `gap` check in the deterministic evaluator (`ANALYZER_VERSION` 2), and glossary wording in the studio. Testing against the live model (gpt-4o-mini at temperature 1.0) showed that prompt rules alone did not hold, so two more deterministic task checks were added: `leak` (a reflexive pronoun, governed preposition or article that gives a Target pattern away) and `jargon` (grammar terms in a Requirement). The new `writing_tasks` columns are nullable. Still to do: add a golden-set case where an English word in a French Draft gives exactly one FR-LEX Card.
   - Writing Task variety (L30–L37). **Done:** the `TextType` catalogue with its register in the task prompt, `pick_text_type` for Any, Task length in words (`TASK_LENGTH_WORDS`), the nullable `text_type` column, `EXAM_TASKS` checked against the official Goethe and DELF sample papers, the Text type dropdown, the exam tag and the word counter. Live generations for every Text type in French (A2) and German (B1) all produced a valid task within the allowed attempts, with the register following the type. The redundant "Next: …" hint was removed from the header after a look at the studio.
   - The Unanalysable submission gate (L28). **Done:** `src/ai/analysable.py` (`FUNCTION_WORDS`, `unanalysable_reason`), `ensure_analysable` in both submission paths, `UnanalysableSubmissionException` (422, `field: "text"`), the `satzwerk.submission.rejections` metric on the rejection panel, and the studio showing the server's message. Still to do: tune `MIN_FUNCTION_WORD_SHARE` against the golden set.
   - Deterministic Weakness ranking, stabilizing check-ins, and Error Ledger cleanup (accelerated L11 + early L10 bridge). **Done:** `src/ai/weaknesses.py` ranks Weaknesses from `first_submission_stats` (56-day lookback, 14-day exponential decay, degraded `0.5×`, per-draft burst dampening, CEFR `2×`, Processability `stage` prerequisite boost, and 30-day L5 Correction reveal boost); `fill_target_patterns` adds recent-task cooldown, group diversity, and a stabilizing-pattern Slot 2 check-in; `GET /ai/ledger` powers the upgraded studio drawer (`focus` and `stabilizing`); and `purge_expired` clears remaining un-repaired debt of expired Drafts from `user_error_ledger`.
   - **Open item, not yet agreed:** a way to delete an account (an endpoint, or a CLI for the beta). L5 keeps carryover until the account is deleted, and no such path exists yet. Every user-owned table already uses `ON DELETE CASCADE` from `users`.
2. **Deployment Stages 1–3.** The learners start writing on the current loop. At the same time, the author builds the golden set (L16–L19).
3. **Once the golden set passes:**
   - The Target outcome check and `target_outcomes`, built as the general Pattern outcome check, with the Repair rule and Removed pattern notice (L29, ADR 0009).
   - The Missing target notice and the Completion rule (L4, L8, L9).
   - Writing Tasks with one Weakness and one Review pattern from `target_outcomes` (replacing the stabilizing-pattern bridge in L10).
   - Then update the definitions of Weakness, Completed draft, Target pattern and Avoidance in `GLOSSARY.md`, and the invariants in `AGENTS.md` (below).
4. **After about 4 weeks of data:**
   - The Progress view (L7).
   - The weekly digest (L14).
   - Opening the app on the next Writing Task (L12).
5. **Deployment Stages 4–5** can slot in between, whenever convenient.

## Later

- **Timed writing** (exam conditions): a Writing Task with a time limit, as in the Goethe and DELF exams. Agreed as wanted, not now.
- **Practising Vocabulary gaps** (L27): a learner's own list of words they wrote in another language, to practise from. It needs the flashcard decision (L2) first.

## Invariants to add to `AGENTS.md` when the code lands

- Target patterns are chosen in Python, never by the LLM. *(L24, added.)*
- A Vocabulary gap gets one word-choice Card, and no other Card depends on its gender or form. *(L25, added.)*

- A Missing target notice is never a Card and never changes the Error Ledger.
- An Unanalysable submission records nothing, and the gate never judges whether a Draft follows its scenario. *(L28, added.)*
- A Repair counts only when its Pattern outcome in the latest Submission is `correct`. Only Target outcomes feed carryover. *(L29.)*
- Carryover rows (`target_outcomes`, `first_submission_stats`) contain only ids, codes, counts and the Analyzer version, never text. *(Added for `first_submission_stats`.)*
- Carryover is recorded from First submissions only. *(Added for `first_submission_stats`.)*
- Bump the Analyzer version whenever a prompt, a model or the evaluator loop changes what Cards are produced. *(Added.)*
