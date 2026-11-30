---
status: accepted
---

# Target patterns gate the Completion of a Writing Task Draft

ADR 0001 credits Avoidance as a Repair: deleting the hard Sentence completes a Draft as surely as fixing it. For a Draft that answers a Writing Task, the Target outcome check (ADR 0002) runs on **every** Submission. The Draft is Completed only when its latest Submission has no Cards and every Target pattern is `correct`. A Target pattern that is `avoided` shows a **Missing target** notice. The notice names the structure the task asked for, never gives a Correction, is never a Card and never enters the Error Ledger. A Repair on a Target pattern counts only if the latest Submission produces that pattern correctly. Drafts written freely keep ADR 0001's rules unchanged.

## Considered options

- **A critic that compares two Submissions**, to tell Avoidance from Repair on every Draft (the option ADR 0001 deferred). Rejected for now: it's a broader judgement with more false positives. The Target outcome check asks a narrower question, "was this one structure produced?", and it is needed for carryover anyway.
- **Making Missing target a Card.** Rejected: a Card describes an Error in the text, and avoiding a structure is not one. As a Card it would enter the ledger and distort the Weakness counts.

## Consequences

- Task Drafts cost one extra narrow LLM call per Submission.
- A learner can no longer finish a task by writing around it. Avoidance on free writing is still credited as a Repair.
