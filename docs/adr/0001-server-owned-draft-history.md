---
status: accepted
---

# Server-owned Draft history and Repair accounting

The Error Ledger only means something if Repairs are real, and until now the browser decided what had been repaired: it sent `is_revision` and a `repaired_patterns` list, and the server decremented the ledger for any listed Pattern that no longer appeared in the new Cards. The server had no record of which Submissions belonged to which Draft. We moved that knowledge to the server. The first Submission creates a Draft (`POST /ai/drafts`). Every Revision is a Submission to that Draft (`POST /ai/drafts/{id}/submissions`). The server stores each Submission's Cards and computes Repairs by diffing them, so a client can no longer claim a Repair, forget a Forfeited repair, or credit a Repair against an Error that was never recorded.

## Rules

- **Only First-submission Errors enter the Error Ledger, and only they can be Repaired.** Errors that are new in a Revision are not recorded, so revising stays a safe place to try a structure. Under the old client-side scheme, fixing an Error the learner had introduced in a Revision decremented an unrelated count from earlier Drafts. This rule removes that.
- **Repairs are counted per Error and follow the Draft's latest Submission.** For each Pattern, a Draft's credit is `max(0, (first_count − latest_count) − forfeits)`. Each Revision applies the difference from the credit given before, so an Error that comes back takes its credit back with it. A Revision can raise a count again, but never above what the Draft's First submission recorded.
- **Only L5 is gated by the server.** Submission responses carry L1–L4. The Correction comes from `POST /ai/drafts/{id}/cards/{card_id}/correction`, which records the reveal. L5 is the only Rung with consequences for the ledger (it forfeits the Repair), so it is the only one worth a round trip. L3 and L4 are hidden only by the UI.
- **A reveal forfeits a Repair only once the revealed Error is gone.** A revealed Card counts as a forfeit when no Card of the same Pattern whose quote contains, or is contained in, the revealed quote is left in the latest Submission. Matching is a substring check, with no fuzzy alignment. Containment was added after the first run against the real LLM, which quoted one Error as "weil ich habe keine Zeit" and then as "ich habe keine Zeit". The same Error revealed twice is one forfeit, and forfeits are capped at the First submission's count. Corrections can only be revealed for Cards of an open Draft's latest Submission. A reveal is therefore always about an Error that is still present, and it changes the ledger only at the next Revision.

  The first version of this rule subtracted every reveal straight away. That counted one case twice: take two `WO-V2` Errors, fix one unaided, then reveal the other's Correction without fixing it yet. The reveal cancelled the credit already earned for the first. When matching still fails because the LLM quotes the same Error with spans that don't contain each other, the Error looks fixed and the forfeit counts early. The rule can under-credit, but it never over-credits.
- **A Draft's language and CEFR level are fixed by its First submission.** A Draft is Completed at its first Submission with no Cards, and accepts no further Submissions.
- **Store the minimum.** The server keeps Cards (quote, Pattern, Explanation, Correction, revealed flag), not the Draft text. Quotes and Corrections are fragments of the learner's writing. So the whole Draft, with its Submissions and Cards, is deleted 30 days after its last Submission (`python -m src.ai.cli purge-drafts`, run on a schedule), and the privacy page says so. Its effects on the ledger have already been applied by then, and a Draft without its Cards could not be revised anyway.

## Considered options

- **Keep the client-claimed repairs** (only a learner's own ledger is at risk). Rejected: the ledger's integrity is the product, and the old scheme was wrong even for an honest client (see the first rule).
- **Gate every Rung on the server.** Rejected: L3 and L4 cost the learner nothing in the ledger, so gating them adds latency and protects nothing.
- **Credit that can only grow** (a Repair, once earned, is kept). Rejected: the ledger should describe what the learner can produce now, not reward a fix that the next Revision undid.

## Consequences

- **Avoidance is credited as a Repair.** A learner who deletes the faulty Sentence, or rewrites it so the structure isn't needed, is credited as if they had produced it. Telling the two apart would need a critic that compares two Submissions, which is a new LLM check with its own false positives. Revisit this once there is data on how often it happens. ADR 0003 closes this gap for the Target patterns of Drafts that answer a Writing Task.
- `is_revision` and `repaired_patterns` disappear from the API, and the demo UI fetches the Correction instead of reading it from the response.
- Gating L5 adds no LLM calls. The Correction is still generated in the Submission's existing loop.
- An Error of the same Pattern that is new in a Revision hides a real fix. If the learner fixes one `WO-V2` Error but introduces another, the count stays the same and no Repair is credited. Like the forfeit rule, this errs toward under-crediting.
