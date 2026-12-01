---
status: accepted
---

# Judged Checks are a soft gate

The Analyzer runs two kinds of Check. Exact Checks (`deterministic_evaluator`) are code, and they guard the invariants the product depends on: verbatim quotes, no leaks, no identity corrections, the draft's language, Hypotheses and Vocabulary gaps. Judged Checks (`semantic_evaluator`) are a second model's opinion: L3 code accuracy, false positives, missed Errors, Vocabulary gap handling and L4 accuracy. Before this decision both kinds were hard, so a critic that kept objecting until `AI_MAX_ITERATIONS` ran out cost the learner their feedback (HTTP 422). A model judge is wrong often enough that this punished learners for the critic's mistakes.

## Decisions

- **When the iterations run out and the last result the critic judged passed every exact Check, serve it as a Degraded analysis** instead of failing. Only a run in which no result passed the exact Checks still raises `CardGenerationFailedException`. The fallback is the *last* result the critic rejected, kept in `State.fallback`, so a later pass that breaks an exact Check doesn't discard it.
- **Precision beats recall.** Before serving, every Card the critic marked `false_positive` is dropped: a false Card teaches that correct text is wrong, while a missed Error is caught by the next Draft. Cards flagged `code`, `gap` or `explanation` are served unchanged, because the Error is probably real. If nothing is left, the First submission Completes the Draft. A Hypothesis covered only by a dropped Card is then neither confirmed nor carded; that is accepted rather than confirming a phrase on the critic's word.
- **The critic's objections must be specific to count** (`admissible_critiques`). A `missed_error` needs a quote that is verbatim in the draft and not already inside a Card. Any other rule needs a Card number that exists. Anything else is ignored. This enforces the precision rule in code, because prompt rules alone don't hold on the live model.
- **A Degraded analysis is not cached**, so a resubmission gets a fresh run. It is recorded in the Error Ledger and carryover like any other, because it is what the learner saw. `first_submission_stats.degraded` marks it, so carryover analysis can exclude or down-weight it (null on rows from before the flag).

## Considered options

- **Keep 422 on any rejection.** This was rejected: the learner loses feedback whenever the critic is wrong, and every invariant that matters is already exact.
- **Serve the critic-rejected result unchanged.** This was rejected because it serves Cards a judge called false positives, which is the most harmful failure (see above).

## Consequences

- `satzwerk.analysis.degraded` counts these runs, and the failure-ratio alert fires on failed + degraded, so a critic and generator that disagree too often still page.
- Degraded rows in the ledger and carryover cannot be identified after the fact without the flag. Never drop it.
