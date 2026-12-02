# Satzwerk

Satzwerk trains German and French learners to produce grammar while writing. A learner submits a Draft, works through graduated feedback, and revises until it is clean; their recurring Errors shape their next Writing Task.

## Writing

**Draft**:
One piece of writing by a learner, across every version of its text.
_Avoid_: Sentence, text, essay

**Submission**:
One check of a Draft's current text, whichever version it is.
_Avoid_: Attempt, analysis, request

**First submission**:
The first Submission of a Draft.

**Revision**:
Any Submission of a Draft after its First submission.
_Avoid_: Attempt #n, retry

**Completed draft**:
A Draft whose latest Submission produced no Cards; it accepts no further Submissions. A Draft that is never completed is simply open, not failed.
_Avoid_: clean draft, finished, closed

**Unanalysable submission**:
A Submission turned away before analysis because it is too short or is mostly not written in the Draft's language. It produces no Cards and counts for nothing. Rough text full of Errors, or text that ignores its Writing Task's scenario, is never unanalysable.
_Avoid_: nonsense, gibberish, off-topic, invalid draft

**Sentence**:
One unit of a Draft's text, as produced by splitting the Draft on sentence boundaries.
_Avoid_: using it for a whole Draft

**Hypothesis**:
A word or phrase the learner marks as uncertain with `?…?` inside a Draft.
_Avoid_: question mark, guess

**Confirmed hypothesis**:
A Hypothesis that turned out to be correct; it gets no Card.

**Refuted hypothesis**:
A Hypothesis that turned out to be wrong; it is an Error like any other and gets a Card.

## Feedback

**Pattern**:
One category of grammatical structure in the taxonomy, belonging to one language.
_Avoid_: error type, category code, rule

**Error**:
One place in a Submission where the learner produced a Pattern wrongly.
_Avoid_: mistake, issue, card

**Card**:
The graduated feedback about one Error, made of five Rungs.
_Avoid_: German card, error card, issue

**Ladder**:
The ordered set of five Rungs on a Card, from least to most help.
_Avoid_: hint levels

**Rung**:
One level of help on a Card: L1 Locate, L2 Underline, L3 Category, L4 Explanation, L5 Rewrite. A Card opens at L2 (which includes L1); each further Rung is shown only when the learner asks.

**Quote**:
The verbatim words of the Draft that contain an Error (L2).

**Pattern summary**:
The fixed one-line description of a Pattern, shown with L3 on every Card of that Pattern.
_Avoid_: hint, taxonomy hint

**Explanation**:
The Error-specific description of the mechanism behind one Error (L4); it never states the Correction.
_Avoid_: hint, rule hint, grammar hint

**Correction**:
The target form for one Error (L5).
_Avoid_: answer, rewrite, fix

## Analysis

**Analyzer**:
The pipeline that turns one Submission's text into Cards.
_Avoid_: grader, checker

**Check**:
One rule an Analyzer result must pass before its Cards are shown: either exact (decided by code) or judged (decided by a second model).
_Avoid_: validator, guard

**Critique**:
What a failed Check reports back to the Analyzer so it can try again; the learner never sees it.
_Avoid_: feedback (feedback means Cards)

**Degraded analysis**:
Cards served after every exact Check passed but a judged Check still objected when the Analyzer ran out of attempts.

## Learner model

**Error Ledger**:
Each learner's count, per Pattern, of Errors made in First submissions that have not since been Repaired.
_Avoid_: ledger badges, error history

**Repair**:
An Error from a Draft's First submission that does not appear in the Draft's latest Revision, produced without its Correction revealed. Counted per Error, so fixing one of two Errors of the same Pattern is one Repair; an Error that reappears in a later Revision is no longer Repaired.
_Avoid_: heal, fix

**Forfeited repair**:
An Error the learner fixed after revealing its Correction (L5); it earns no Repair. Revealing the Explanation (L4) forfeits nothing.

**Avoidance**:
Removing or rewriting around a structure instead of producing it correctly. It is indistinguishable from a Repair today and is credited as one.

**Weakness**:
One of a learner's three highest-ranked treatable Patterns in a language, derived from their Error Ledger.
_Avoid_: ledger entry, focus area

**Writing Task**:
An everyday scenario the learner writes a Draft in response to, with a Text type, a Task length, one Requirement per Target pattern, and a Word bank. A Draft answers at most one Writing Task; a Draft written freely answers none. Many Drafts can answer the same Writing Task (a learner may start over).
_Avoid_: writing prompt, prompt, topic, exercise ("prompt" means the instructions sent to an LLM)

**Text type**:
The communicative purpose and register of a Writing Task, taken from the writing tasks of the Goethe and DELF exams: Message, Personal email, Formal email, Story, Opinion or Complaint. The learner picks one, or leaves it on Any and one is chosen for them. A Draft is never judged on whether it fits its Text type.
_Avoid_: genre, format, exam task, prompt type

**Task length**:
About how many words the learner chose to write for a Writing Task: Short (about 30), Medium (about 60) or Long (about 120). It is guidance, never enforced.
_Avoid_: word limit, size

**Requirement**:
The line of a Writing Task that tells the learner what to express so that they produce one Target pattern, without saying where in the sentence it goes.
_Avoid_: constraint, grammar rule

**Word bank**:
The few words a Writing Task's scenario needs, given in dictionary form (nouns with their article, verbs as infinitives) with their English meaning, so that vocabulary does not block the grammar. It stays closed until the learner opens it, and opening it costs nothing.
_Avoid_: vocabulary list, glossary, hints

**Vocabulary gap**:
A word the learner wrote in another language because they did not know it in the Draft's language. It is an Error of the word-choice Pattern, and no other Card may depend on its gender or form. A loanword listed in a standard dictionary of the Draft's language, a proper name, or a foreign word the learner put in quotation marks (a deliberate quotation) is never a Vocabulary gap.
_Avoid_: unknown word, English word

**Target pattern**:
A Pattern that a Writing Task requires the learner to produce.
_Avoid_: weakness (they are chosen from Weaknesses today, but the terms are independent)

**Review pattern**:
A Target pattern chosen because the learner has produced it before and hasn't been tested on it for the longest, rather than because it is a Weakness.
_Avoid_: revision pattern (Revision means a later Submission)

**Pattern outcome**:
Whether a Submission produced a given Pattern correctly, wrongly, or not at all (avoided). A Repair counts only when the Pattern's outcome in the latest Submission is correct.
_Avoid_: attempt, score, verdict

**Target outcome**:
The Pattern outcome of a Target pattern. Carryover is measured only on Target outcomes, never on other Pattern outcomes.
_Avoid_: attempt, score

**Missing target**:
A notice that a Submission avoided one of its Target patterns; it names the structure, gives no Correction, and is not a Card.
_Avoid_: missing card, avoidance error

**Removed pattern**:
A notice that a Revision avoided a Pattern that its First submission had an Error in, so no Repair is credited for it. It names the structure, gives no Correction, is not a Card, and does not stop the Draft from being Completed.
_Avoid_: Missing target (that one is about a Writing Task's Target patterns), avoidance error

## Progress

**Carryover**:
A learner producing a Pattern correctly, without help, in later Drafts; measured from First submissions over the weeks.
_Avoid_: improvement, learning gain, retention (Retention means coming back)

**Analyzer version**:
The version of the feedback pipeline (prompts, models, evaluator loop) that produced a Submission's Cards and Target outcomes.
_Avoid_: model version, prompt version

**Practice day**:
A day on which the learner submitted at least one Revision or Completed a Draft.
_Avoid_: active day, session

**Streak**:
The number of consecutive weeks in which the learner had at least three Practice days.
_Avoid_: daily streak
