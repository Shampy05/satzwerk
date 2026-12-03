from typing import cast

import structlog

from src.ai.constants import PLACEMENT_CODES, TAXONOMY, WORD_CHOICE_CODE, Language
from src.ai.llm import structured_critic_llm, structured_generator_llm
from src.ai.metrics import evaluator_rejections
from src.ai.prompts import build_critic_messages, build_generator_messages
from src.ai.schema import Analysis, CriticRule, SemanticEvaluation
from src.ai.state import Critique, State
from src.ai.utils import (
    hypothesis_marker_spans,
    inside_quotation,
    leaked_words,
    moves_a_word,
    quote_spans,
)
from src.observability import tracer

log = structlog.get_logger(__name__)


async def generator(state: State):
    with tracer.start_as_current_span("ai.node.generator") as span:
        iteration = state["iterations"] + 1
        span.set_attribute("ai.iteration", iteration)
        span.set_attribute("ai.has_critique", bool(state["critiques"]))

        language = state.get("language", Language.DE)
        messages = build_generator_messages(
            draft=state["draft"],
            critiques=state["critiques"],
            previous_analysis=state["analysis"],
            cefr_level=state.get("cefr_level"),
            language=language,
        )

        result = without_quoted_gaps(
            state["draft"],
            cast(Analysis, await structured_generator_llm.ainvoke(messages)),
            language,
        )
        span.set_attribute("ai.cards_count", len(result.cards))
        log.debug(
            "generator.completed", iteration=iteration, cards_count=len(result.cards)
        )
        return {"analysis": result, "iterations": iteration}


def deterministic_evaluator(state: State):
    with tracer.start_as_current_span("ai.node.deterministic_evaluator") as span:
        analysis = state["analysis"]
        if analysis is None:
            raise ValueError("Evaluator called before analysis was generated.")

        expected_language = state.get("language", Language.DE)
        draft = state["draft"]
        critiques: list[Critique] = []

        for i, card in enumerate(analysis.cards, start=1):
            if card.quote not in draft:
                critiques.append(
                    Critique(
                        i,
                        "verbatim",
                        "The quote was not found verbatim in the draft. Copy the "
                        "exact characters from the learner's text.",
                    )
                )

            if leaked := leaked_words(card.quote, card.correction, card.explanation):
                shown = ", ".join(f"'{w}'" for w in leaked)
                critiques.append(
                    Critique(
                        i,
                        "leak",
                        f"The explanation gives the answer away: it contains {shown} "
                        f"from the correction '{card.correction}'. Describe the "
                        "mechanism without writing those words.",
                    )
                )

            if card.quote.strip() == card.correction.strip():
                critiques.append(
                    Critique(
                        i,
                        "noop",
                        f"The correction '{card.correction}' is identical to the "
                        "quote. If there is an error, the correction must differ "
                        "from the quote.",
                    )
                )

            if card.pattern_code in PLACEMENT_CODES and not moves_a_word(
                card.quote, card.correction
            ):
                critiques.append(
                    Critique(
                        i,
                        "order",
                        f"Pattern code '{card.pattern_code}' is for a word in the "
                        f"wrong place, but the correction '{card.correction}' "
                        f"moves no word of the quote '{card.quote}': it only "
                        "changes or adds words where they stand. Choose the code "
                        "for what the correction changes (a verb ending that "
                        "doesn't match its subject is `V-KONJ`). If a word "
                        "really is out of place, quote enough of the clause to "
                        "show it moving.",
                    )
                )

            card_lang = TAXONOMY[card.pattern_code]["language"]
            if card_lang != expected_language:
                critiques.append(
                    Critique(
                        i,
                        "language",
                        f"Pattern code '{card.pattern_code}' belongs to language "
                        f"'{card_lang}', but the draft language is "
                        f"'{expected_language}'. Choose a valid "
                        f"'{expected_language}' pattern code.",
                    )
                )

        critiques += _hypothesis_critiques(draft, analysis)
        critiques += _gap_critiques(analysis, expected_language)

        failed_checks = [c.check for c in critiques]
        for check in failed_checks:
            evaluator_rejections.add(
                1, {"check": check, "language": str(expected_language)}
            )

        span.set_attribute("ai.iteration", state["iterations"])
        span.set_attribute("ai.is_valid", not critiques)
        span.set_attribute("ai.failed_checks", sorted(set(failed_checks)))

        if critiques:
            log.info(
                "evaluator.rejected",
                evaluator="deterministic",
                checks=sorted(set(failed_checks)),
                iteration=state["iterations"],
                language=str(expected_language),
            )
            return {"is_valid": False, "critiques": critiques}

        return {"is_valid": True, "critiques": []}


def _hypothesis_critiques(draft: str, analysis: Analysis) -> list[Critique]:
    """Invariant 9: each marker is confirmed or carded, never both or neither."""
    critiques: list[Critique] = []
    markers = hypothesis_marker_spans(draft)
    marked = {_squash(inner) for _, _, inner in markers}
    confirmed = {_squash(h) for h in analysis.confirmed_hypotheses}

    for hypothesis in analysis.confirmed_hypotheses:
        phrase = _squash(hypothesis)
        if phrase not in marked:
            allowed = ", ".join(f"'{m}'" for m in sorted(marked)) or "none"
            critiques.append(
                Critique(
                    None,
                    "hypothesis",
                    f"Confirmed hypothesis '{hypothesis}' is not a phrase the "
                    "learner wrapped in '?...?' markers. Only list marked phrases "
                    "(without the '?'s) that are correct. Marked phrases in this "
                    f"draft: {allowed}.",
                )
            )
            continue
        flagged = next(
            (
                (i, card.quote)
                for i, card in enumerate(analysis.cards, start=1)
                if phrase in _squash(card.quote) or _squash(card.quote) in phrase
            ),
            None,
        )
        if flagged is not None:
            critiques.append(
                Critique(
                    flagged[0],
                    "hypothesis",
                    f"Confirmed hypothesis '{hypothesis}' overlaps the card for "
                    f"'{flagged[1]}'. A phrase with an error is not confirmed: "
                    "remove it from `confirmed_hypotheses`, or remove the card if "
                    "the phrase is correct.",
                )
            )

    card_spans = [
        span for card in analysis.cards for span in quote_spans(draft, card.quote)
    ]
    for start, end, inner in markers:
        if _squash(inner) in confirmed:
            continue
        if any(s < end and start < e for s, e in card_spans):
            continue
        critiques.append(
            Critique(
                None,
                "coverage",
                f"The learner marked '?{inner}?' as a hypothesis, but it is "
                "neither in `confirmed_hypotheses` nor inside any card's quote. "
                f"If it is correct, add '{inner}' to `confirmed_hypotheses`; if "
                "it has an error, give that error a card.",
            )
        )
    return critiques


def _gap_critiques(analysis: Analysis, language: Language) -> list[Critique]:
    """Invariant 10: no other Card may rewrite a Vocabulary gap."""
    word_choice = WORD_CHOICE_CODE[language]
    gaps = [
        (i, card.quote.strip())
        for i, card in enumerate(analysis.cards, start=1)
        if card.pattern_code == word_choice and card.quote.strip()
    ]
    critiques: list[Critique] = []
    for i, card in enumerate(analysis.cards, start=1):
        for gap_index, gap in gaps:
            if gap_index == i or gap not in card.quote or gap in card.correction:
                continue
            critiques.append(
                Critique(
                    i,
                    "gap",
                    f"It rewrites '{gap}', which already has its own "
                    f"`{word_choice}` card (Card {gap_index}). Keep '{gap}' "
                    "unchanged in this correction, or remove this card if that "
                    "word was its only error.",
                )
            )
    return critiques


def _squash(text: str) -> str:
    """Collapse whitespace, so ' au  professeur ' matches the marker."""
    return " ".join(text.split())


async def semantic_evaluator(state: State):
    with tracer.start_as_current_span("ai.node.semantic_evaluator") as span:
        analysis = state["analysis"]
        if analysis is None:
            raise ValueError("Semantic evaluator called before analysis was generated.")

        language = state.get("language", Language.DE)
        messages = build_critic_messages(
            draft=state["draft"],
            analysis=analysis,
            language=language,
        )

        evaluation: SemanticEvaluation = cast(
            SemanticEvaluation, await structured_critic_llm.ainvoke(messages)
        )
        critiques = admissible_critiques(
            state["draft"], analysis, evaluation, language
        )

        span.set_attribute("ai.iteration", state["iterations"])
        span.set_attribute("ai.is_valid", not critiques)
        span.set_attribute("ai.critiques_count", len(critiques))
        span.set_attribute(
            "ai.ignored_critiques_count", len(evaluation.critiques) - len(critiques)
        )

        if not critiques:
            return {"is_valid": True, "critiques": [], "fallback": None}

        failed_checks = [c.check for c in critiques]
        for check in failed_checks:
            evaluator_rejections.add(1, {"check": check, "language": str(language)})
        log.info(
            "evaluator.rejected",
            evaluator="semantic",
            checks=sorted(set(failed_checks)),
            critiques_count=len(critiques),
            iteration=state["iterations"],
            language=str(language),
        )
        return {
            "is_valid": False,
            "critiques": critiques,
            "fallback": without_rejected_cards(analysis, critiques),
        }


def admissible_critiques(
    draft: str,
    analysis: Analysis,
    evaluation: SemanticEvaluation,
    language: Language,
) -> list[Critique]:
    """The critic's objections that are specific enough to act on.

    Precision wins over recall: a missed Error counts only when its quote is
    verbatim in the draft, no Card already covers it and it isn't inside a
    quotation (L39), and a Card-level objection only when it names a Card
    that exists. A `code` objection also has to name a different code of the
    draft's language: the critic often says a code is wrong while naming the
    one the Card already has, and a `code` objection drops the Card from a
    Degraded analysis.
    """
    card_spans = [
        span for card in analysis.cards for span in quote_spans(draft, card.quote)
    ]
    critiques: list[Critique] = []
    for item in evaluation.critiques:
        check = f"semantic.{item.rule.value}"
        if item.rule is CriticRule.MISSED_ERROR:
            spans = quote_spans(draft, item.quote.strip())
            if not spans:
                continue
            if all(any(s < e2 and s2 < e for s2, e2 in card_spans) for s, e in spans):
                continue
            if inside_quotation(draft, item.quote):
                continue
            critiques.append(
                Critique(None, check, f"Missed error in '{item.quote}': {item.message}")
            )
            continue
        if item.card is None or not 1 <= item.card <= len(analysis.cards):
            continue
        message = item.message
        if item.rule is CriticRule.CODE:
            right = item.pattern_code
            if (
                right is None
                or right == analysis.cards[item.card - 1].pattern_code
                or TAXONOMY[right]["language"] != language
            ):
                continue
            message = f"{message} The right code is `{right}`."
        critiques.append(Critique(item.card, check, message))
    return critiques


def without_quoted_gaps(draft: str, analysis: Analysis, language: Language) -> Analysis:
    """Drop word-choice Cards on words the learner put in quotation marks (L39).

    A foreign word in quotation marks is a deliberate quotation, not a
    Vocabulary gap, so it gets no Card however the model handles it.
    """
    word_choice = WORD_CHOICE_CODE[language]
    return Analysis(
        cards=[
            card
            for card in analysis.cards
            if card.pattern_code != word_choice
            or not inside_quotation(draft, card.quote)
        ],
        confirmed_hypotheses=list(analysis.confirmed_hypotheses),
    )


_UNSERVABLE_CHECKS = frozenset({"semantic.false_positive", "semantic.code"})


def without_rejected_cards(analysis: Analysis, critiques: list[Critique]) -> Analysis:
    """The analysis a Degraded analysis serves (ADR 0008).

    Cards the critic called valid text, or filed under the wrong code, are
    dropped: served, they would teach that correct text is wrong, or the wrong
    mechanism, and count in the Error Ledger under a code the learner didn't
    get wrong.
    """
    dropped = {c.card for c in critiques if c.check in _UNSERVABLE_CHECKS and c.card}
    return Analysis(
        cards=[c for i, c in enumerate(analysis.cards, start=1) if i not in dropped],
        confirmed_hypotheses=list(analysis.confirmed_hypotheses),
    )
