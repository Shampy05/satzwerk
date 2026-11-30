---
status: accepted
---

# Measure carryover from Target outcomes in First submissions

The Error Ledger can't show learning. It only goes down when a Revision removes an Error, which shows that the learner can fix something once it's pointed out. It never decays, and Avoidance reduces it just as well as a real Repair does. We measure **carryover** instead: whether a learner produces a Pattern correctly, without help, in later Drafts. The main signal is the **Target outcome** (`correct`, `wrong` or `avoided`) of each Target pattern in a First submission that answers a Writing Task. Errors per 100 words across all First submissions is the secondary signal.

Carryover is stored as rows that hold no text (`target_outcomes`, `first_submission_stats`). They have no foreign key to `drafts`, so they outlive the 30-day Card retention in ADR 0001, and they're kept until the account is deleted. Each row records the **Analyzer version** that produced it. Weaknesses are ranked from the last 4 weeks of `first_submission_stats`, not from the ledger. The ledger and Repairs stay as the learner's visible count of open Errors.

## Considered options

- **Errors per 100 words only.** It's free to compute, but it can't see Avoidance. A learner who stops attempting the subjunctive looks as if they learned it.
- **Errors per attempt for every Pattern.** The LLM would have to count correct uses of all 42 codes. That means a large schema change, an eval surface for every code, and LLMs are unreliable at counting.
- **Keep ranking Weaknesses from the ledger.** It's cheaper, but it chooses tasks from a signal we know is stale and that a Repair inside one Draft can empty.

## Consequences

- Only Drafts that answer a Writing Task measure carryover well. Drafts written freely contribute only the per-100-words signal.
- The Target outcome check is a new LLM judgement. It goes live only after it passes the golden set.
- Retention changes: the privacy page must list carryover rows as kept until the account is deleted, which needs a way to delete an account.
- A change to a prompt or model can't silently pass as learner progress, because rows from different Analyzer versions are marked on the Progress view's timeline.
