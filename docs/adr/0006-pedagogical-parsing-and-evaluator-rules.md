---
status: accepted
---

# Pedagogical parsing, evaluator checks, and streak calculation

The analysis pipeline, Writing Task validator, and streak calculator encode language-specific and pedagogical invariants that are non-obvious from the data structures alone.

## Decisions

- **Hypothesis markers exclude spaced punctuation:** `_HYPOTHESIS_MARKER` requires a non-whitespace character immediately inside both `?` delimiters (`?zu den?`). French typography places a (often non-breaking) space before `?` (`"Tu viens ?"`), so requiring hugged delimiters prevents French question marks from being misparsed as hypothesis markers.
- **Word counting requires alphanumeric characters:** `count_words` counts a whitespace-delimited token only if it matches `_HAS_LETTER_OR_DIGIT` (`[^\W_]`). This prevents French spaced punctuation (`"Tu viens ?"`, `"« Bonjour »"`) and standalone dashes or ellipses from inflating word counts, while keeping elided or hyphenated forms (`"L'homme"`, `"peut-être"`) as single words and leaving `?word?` markers neutral.
- **Deterministic evaluator checks (invariants 9 and 10):**
  - Confirmed hypotheses must match the collapsed interior of a `?…?` marker in the draft and must never overlap any Card's quote; confirming an erroneous phrase would teach the error.
  - Every `?…?` marker must be covered (`coverage`): either confirmed, or overlapped (by character span in the draft) by a Card's quote. This used to be the critic's first rule; code decides it exactly and for free.
  - A leak (invariant 2) is judged on the words the Correction *adds* to the quote, matched case-insensitively as whole words (`leaked_words`). A plain substring test rejected French article Cards whose Explanation said "artic**le**" or "ru**le**", and missed a leak of only the changed word in a longer Correction. A Correction that adds no words is a reorder or a change of case; for those, the whole Correction must not appear as a phrase in the Explanation (case-sensitively for a change of case). Paraphrased leaks are left to the critic's `explanation` rule (ADR 0008).
  - Vocabulary gaps produce exactly one word-choice Card (`WORD_CHOICE_CODE[language]`); any other Card whose quote contains that gap's quote and whose correction rewrites it is rejected, because a foreign word has no target-language gender or inflection to grade.
- **Writing Task pre-validation and leak checks:**
  - `check_answerable` validates `writing_task_id` before invoking the LLM so a missing, foreign, or mismatched-level task costs zero tokens.
  - `_target_form_leaks` checks Word bank lemmas and Requirement `*trigger*` words for forms that give away a Target pattern (reflexive pronouns for `V-REFL`/`FR-REFL`, governed prepositions for `PREP-W`/`FR-INF`, leading articles for `ART-GEN`/`FR-GEN`). Because Word bank nouns always carry their dictionary article, the `_ARTICLE_FIRST` check applies only to Requirement trigger words, not Word bank lemmas.
  - `_JARGON` rejects grammar terminology in Requirements (outside `*trigger*` spans) because the UI already displays the Pattern name beside each Requirement; grammar jargon turns a communicative prompt into a mechanical drill.
- **ISO-week streak stepping by calendar dates:** `compute_streak` walks backward from last week in 7-day `timedelta` steps rather than decrementing ISO week numbers, which handles 52-week and 53-week ISO years (e.g. 2026-W53 crossing into January 2027) without special cases.

## Consequences

- Any change to `_HYPOTHESIS_MARKER`, `count_words`, or deterministic evaluator checks that alters Cards or word counts must bump `ANALYZER_VERSION`.
- Adding a new language requires verifying its punctuation and dictionary-form conventions against these parsers and leak checks.
