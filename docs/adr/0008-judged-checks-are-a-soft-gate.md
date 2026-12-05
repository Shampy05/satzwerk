---
status: accepted
---

# Judged Checks are a soft gate

The Analyzer runs two kinds of Check. Exact Checks (`deterministic_evaluator`) are code, and they guard the invariants the product depends on: verbatim quotes, no leaks, no identity corrections, the draft's language, Hypotheses and Vocabulary gaps. Judged Checks (`semantic_evaluator`) are a second model's opinion: L3 code accuracy, false positives, missed Errors, Vocabulary gap handling and L4 accuracy. Before this decision both kinds were hard, so a critic that kept objecting until `AI_MAX_ITERATIONS` ran out cost the learner their feedback (HTTP 422). A model judge is wrong often enough that this punished learners for the critic's mistakes.

## Decisions

- **When the iterations run out and the last result the critic judged passed every exact Check, serve it as a Degraded analysis** instead of failing. Only a run in which no result passed the exact Checks still raises `CardGenerationFailedException`. The fallback is the *last* result the critic rejected, kept in `State.fallback`, so a later pass that breaks an exact Check doesn't discard it.
- **Precision beats recall.** Before serving, every Card the critic marked `false_positive`, `code`, `explanation` or `correction` is dropped (`without_rejected_cards`; the last two from `ANALYZER_VERSION` 8). A false Card teaches that correct text is wrong. A Card under the wrong code teaches the wrong mechanism, because L3 and usually L4 name it, and it counts in the Error Ledger and carryover under a code the learner didn't get wrong. A missed Error is caught by the next Draft. Cards flagged `gap` are served unchanged, because the Error is probably real and its code is right. `explanation` Cards were served too until a Degraded analysis served *c'est la saison → il est la saison*: the critic had filed it under `explanation`, but the correction itself was wrong, and it taught the wrong rule. If nothing is left, the First submission Completes the Draft. A Hypothesis covered only by a dropped Card is then neither confirmed nor carded; that is accepted rather than confirming a phrase on the critic's word.
- **The critic's objections must be specific to count** (`admissible_critiques`). A `missed_error` needs a quote that is verbatim in the draft and not already inside a Card. Any other rule needs a Card number that exists. A `code` objection must also name, in `pattern_code`, a code of the draft's language that differs from the Card's (from `ANALYZER_VERSION` 7). Three `code` objections in a row said a Card's code was wrong while naming that same code, and one of them dropped the only Card of a Draft full of Errors, which was then served as "no Errors found". A `gap` objection to a one-word word-choice Card is ignored (from `ANALYZER_VERSION` 8): that Card is the gap's own Card, and the critic raising it twice made the retry drop both the gap Card and an agreement Card from a First submission. So is a `missed_error` or `correction` objection whose message names a Vocabulary gap's word or translation: it asks for an adjective to agree with the gap, which invariant 10 forbids, and on one Draft these made 9 of 12 eval runs Degraded. Anything else is ignored. This enforces the precision rule in code, because prompt rules alone don't hold on the live model.
- **A Degraded analysis is not cached**, so a resubmission gets a fresh run. It is recorded in the Error Ledger and carryover like any other, because it is what the learner saw. `first_submission_stats.degraded` marks it, so carryover analysis can exclude or down-weight it (null on rows from before the flag).

## Considered options

- **Keep 422 on any rejection.** This was rejected: the learner loses feedback whenever the critic is wrong, and every invariant that matters is already exact.
- **Serve the critic-rejected result unchanged.** This was rejected because it serves Cards a judge called false positives, which is the most harmful failure (see above).
- **Serve `code`-flagged Cards unchanged** (the first version of this decision, until `ANALYZER_VERSION` 6). This was dropped after a Degraded analysis served *geht ich → gehe ich* as WO-V2 (verb-second), when it was an ending error. The L4 explanation sent the learner looking for a misplaced verb, and the ledger counted a V2 Error they hadn't made. Keeping such a Card but leaving it out of the ledger was also considered. It would still teach the wrong mechanism, and it would need a per-Card flag through Repairs and carryover.

## Consequences

- `satzwerk.analysis.degraded` counts these runs, and the failure-ratio alert fires on failed + degraded, so a critic and generator that disagree too often still page.
- Degraded rows in the ledger and carryover cannot be identified after the fact without the flag. Never drop it.
