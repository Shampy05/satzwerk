---
status: accepted
---

# Repairs require a correct Pattern outcome

ADR 0003 stopped Avoidance from being credited as a Repair only for Drafts that answer a Writing Task. A free Draft still had the hole, in its strongest form: a learner gets three Cards, replaces the whole text in a Revision with one clean, unrelated sentence, and every Error counts as Repaired. The Draft text is never stored (ADR 0001), so the old and new text can't be compared. We generalise the Target outcome check into a **Pattern outcome** check (`correct`, `wrong`, `avoided` for any Pattern) and run it on every Draft. **A Repair counts only when its Pattern's outcome in the latest Submission is `correct`.**

## Decisions

- **The check runs only on a Revision where `compute_repair_credits` would credit a gain**, on just the Patterns that gained, in one call to the `critic` deployment. Other Revisions cost nothing extra. The check labels outcomes and never produces Cards.
- **`avoided` earns no Repair**, and the Error stays in the Error Ledger. On a free Draft, the learner sees a **Removed pattern** notice (it names the structure, gives no Correction, and is not a Card). The Draft still Completes. Unlike a Writing Task, a free Draft never asked for that structure, so blocking Completion could leave a Draft open forever over a Sentence the learner simply cut. Drafts that answer a Writing Task keep ADR 0003's stricter rule.
- **`wrong` with no Card for that Pattern means the Analyzer and the check disagree.** It earns no Repair and is counted under its own `check` label.
- **Only Target outcomes feed carryover and the Review pattern** (ADR 0002, learning plan L4 and L10). Other Pattern outcomes only decide Repairs: a free Draft is not a controlled chance to produce a structure.

## Considered options

- **Accept the hole for free Drafts** (ADR 0003's position). Rejected: it lets the ledger shrink for structures the learner never produced again.
- **Free Drafts earn no Repairs at all.** Rejected: it removes the reward for real revision work on the Drafts learners write most freely.
- **A critic that compares two Submissions.** Still rejected, for ADR 0003's reasons. It's a broader judgement, and it would need the previous text.

## Consequences

- Credited Repairs depend on a model judgement, so a check that wrongly says `avoided` costs a learner a Repair they earned. The disagreement metric and the golden set (learning plan L19) cover this.
- This is built together with the Target outcome check, as one mechanism.
