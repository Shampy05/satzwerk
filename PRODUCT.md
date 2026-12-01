# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Primary:** self-directed adult learners writing German or French at CEFR A1–B2. The first two are the author and their partner, writing **French at A2–B1**. They practise on their own time, often on a phone, and they have no teacher. Their job is to make grammar they already *know* come out right when they *write*.
- **Next:** an invite-only beta of roughly 5–50 self-directed adults (`docs/deployment-plan.md`).
- **Secondary:** recruiters and interviewers who look at the public repo and the demo. Design decisions serve learners. Reviewers should see the craft in a product that is plainly useful, not in features added for show.
- **Out of scope:** classrooms, teachers and rosters (learning plan L1).

## Product Purpose

Satzwerk is a closed-loop writing-production trainer. The learner writes a Draft for a Writing Task, gets graduated feedback on Cards after submitting, revises until the Draft is clean, and their recurring Errors shape the next Writing Task. It trains **procedural** grammar (producing a structure while writing), not **declarative** grammar (knowing the rule).

Success is measured by **carryover**: fewer Errors per Pattern in First submissions over the weeks. **Retention**, meaning learners keep coming back, is the guardrail. The Repair rate within one Draft is only a diagnostic (L3).

## Positioning

Most correction tools hand over the fixed sentence. Satzwerk protects the learner's **retrieval effort**: each Card opens at Underline (L2, which also shows Locate, L1) and goes up the 5-rung ladder (Category, Explanation, Rewrite) one rung at a time, and only when the learner asks. The server tracks what was repaired without a revealed Correction and feeds Weaknesses back into targeted Writing Tasks that counter Avoidance. The approach is grounded in SLA research (Processability Theory, Schachter's avoidance, Sweller's cognitive load, Ferris on treatable errors).

## Operating Context

- **The loop:** Writing Task → Draft → Submission → Cards (L1–L4; L5 on request) → Revision *n* → Completed Draft → Error Ledger → next Writing Task.
- **Writing Task card:** a scenario, a Requirements checklist labelled with Pattern names (codes are never shown to learners), and a Word bank of 4–6 dictionary-form words with English glosses. A Task length switch (Short, Medium or Long) affects only the next task.
- **Hypothesis markers:** learners wrap an uncertain phrase in `?…?` to ask for a specific check.
- **Streak:** consecutive ISO weeks with at least 3 Practice days. There are no daily nudges. An opt-in weekly digest is planned (L14).
- **Access:** invite-only sign-up from an `/ai/demo?invite=` link, then email verification, sign-in and password reset, all on the same page.
- Vocabulary is defined in `GLOSSARY.md`. UI wording follows it exactly: "Writing Task", "New Writing Task", "Revision *n*" (L26).

## Capabilities and Constraints

- **Built:** sign-in flows, First submission and Revision, the graduated Card ladder with server-recorded reveals, the Error Ledger, Writing Tasks with Requirements, Word bank and Task length, Practice days and the Streak badge.
- **Planned, not built** (`docs/learning-plan.md`): Target outcomes and the Missing target notice (L8, L9), Review patterns (L10), a Progress view with one line per Pattern over the weeks marking Analyzer-version bumps (L7), opening on the next Writing Task (L12), the weekly digest (L14), and account deletion (an open item).
- **The UI surface** is one same-origin page served by the API (`GET /ai/demo`, `src/ai/demo_html.py`): HTML with Tailwind from the CDN, held in a Python string, with no build step and no CORS (D32). A separate frontend is deferred to *Later*.
- **Pedagogical constraints the UI must uphold** (`AGENTS.md` invariants): feedback appears only after submission, never as the learner types. Rungs reveal one at a time, only on request. L4 never shows the correction. L2 quotes are underlined verbatim in the Draft.
- **Security:** tokens live in `localStorage`, so learner and Card text goes into the page only through `escapeHtml` or `textContent`.
- **Privacy:** Draft text is never stored on the server. Cards are kept for 30 days. Carryover rows hold no text.

## Brand Commitments

- **Name:** Satzwerk.
- **Voice:** a calm, plain coach. Copy is short and neutral. It never praises or scolds ("Great job!" is out) and never uses streak-pressure or urgency language. Feedback copy describes what to look at, never the answer.
- **Terminology:** the `GLOSSARY.md` terms are binding in the UI.

## Evidence on Hand

- Product rationale and research grounding: `README.md`, `docs/learning-plan.md`, ADRs 0001–0006 in `docs/adr/`.
- Demo walkthrough: `docs/demo-guide.md`.
- Error taxonomy (24 German and 20 French codes, with CEFR level and stage): `src/ai/constants.py`.
- **Absent:** no testimonials, no user counts, no outcome or carryover results, no press. The beta has not launched. Don't fabricate any of these.

## Product Principles

1. **Protect retrieval effort.** The learner works out the fix, and the interface gives only as much help as asked for, one rung at a time.
2. **Feedback after submission, never during.** Writing time is for producing, not for being corrected.
3. **Judge every feature by carryover, guarded by retention.** Don't add engagement mechanics that reward low-effort Drafts.
4. **One language everywhere.** Glossary terms in the UI match the code and docs. Pattern names appear, but raw codes don't.
5. **Stay narrow.** Satzwerk is a writing-production trainer and not a chat tutor. Flashcards are the only adjacent feature on the table, and only later.

## Accessibility & Inclusion

- **WCAG 2.2 AA:** AA contrast, full keyboard operation, visible focus and `prefers-reduced-motion` support.
- **Phone-first (L15):** a single column with large tap targets. Hover-only affordances are not allowed.
- Learner text in German and French must render umlauts, accents, ß and ligatures correctly, and the page must keep `lang` attributes accurate for screen readers.
