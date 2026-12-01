from typing import cast

import structlog

from src.ai.constants import TAXONOMY, WORD_CHOICE_CODE, Language
from src.ai.llm import structured_critic_llm, structured_generator_llm
from src.ai.metrics import DeterministicCheck, evaluator_rejections
from src.ai.prompts import build_critic_messages, build_generator_messages
from src.ai.schema import Analysis, SemanticEvaluation
from src.ai.state import State
from src.ai.utils import hypothesis_markers
from src.observability import tracer

log = structlog.get_logger(__name__)


async def generator(state: State):
    with tracer.start_as_current_span("ai.node.generator") as span:
        iteration = state["iterations"] + 1
        span.set_attribute("ai.iteration", iteration)
        span.set_attribute("ai.has_critique", bool(state["critique"]))

        language = state.get("language", Language.DE)
        messages = build_generator_messages(
            draft=state["draft"],
            critique=state["critique"],
            previous_analysis=state["analysis"],
            cefr_level=state.get("cefr_level"),
            language=language,
        )

        result: Analysis = cast(
            Analysis, await structured_generator_llm.ainvoke(messages)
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
        critiques: list[str] = []
        failed_checks: list[DeterministicCheck] = []

        for i, card in enumerate(analysis.cards, start=1):
            card_label = f"Card {i} ('{card.quote}')"

            # Check 1: Verbatim Substring Check
            if card.quote not in state["draft"]:
                failed_checks.append("verbatim")
                critiques.append(
                    f"{card_label}: Quote was not found verbatim in the draft. Copy the "
                    "exact characters from the learner's text."
                )

            # Check 2: Leak Check (L4 != L5)
            if card.correction.lower() in card.explanation.lower():
                failed_checks.append("leak")
                critiques.append(
                    f"{card_label}: You leaked the answer '{card.correction}' inside your explanation! "
                    "Rewrite that explanation without using that phrase."
                )

            # Check 3: No-Op Check (L5 != L2)
            if card.quote.strip() == card.correction.strip():
                failed_checks.append("noop")
                critiques.append(
                    f"{card_label}: Correction '{card.correction}' is identical to the quote."
                    "If there is an error, the correction must differ from the quote."
                )

            # Check 4: Language Taxonomy Check
            card_lang = TAXONOMY[card.pattern_code]["language"]
            if card_lang != expected_language:
                failed_checks.append("language")
                critiques.append(
                    f"{card_label}: Pattern code '{card.pattern_code}' belongs to language '{card_lang}', "
                    f"but the draft language is '{expected_language}'. Choose a valid '{expected_language}' pattern code."
                )

        # Check 5: Confirmed hypotheses (invariant 9). Only a phrase the learner
        # wrapped in ?...? can be confirmed, and never one a Card flags: a wrong
        # form shown as "confirmed correct" teaches the error.
        marked = {_squash(m) for m in hypothesis_markers(state["draft"])}
        for hypothesis in analysis.confirmed_hypotheses:
            phrase = _squash(hypothesis)
            if phrase not in marked:
                failed_checks.append("hypothesis")
                allowed = ", ".join(f"'{m}'" for m in sorted(marked)) or "none"
                critiques.append(
                    f"Confirmed hypothesis '{hypothesis}' is not a phrase the learner "
                    "wrapped in '?...?' markers. Only list marked phrases (without the "
                    f"'?'s) that are correct. Marked phrases in this draft: {allowed}."
                )
                continue
            flagged = next(
                (
                    card.quote
                    for card in analysis.cards
                    if phrase in _squash(card.quote) or _squash(card.quote) in phrase
                ),
                None,
            )
            if flagged is not None:
                failed_checks.append("hypothesis")
                critiques.append(
                    f"Confirmed hypothesis '{hypothesis}' overlaps the error card for "
                    f"'{flagged}'. A phrase with an error is not confirmed: remove it "
                    "from `confirmed_hypotheses`, or remove the card if the phrase is "
                    "correct."
                )

        # Check 6: Vocabulary gaps (invariant 10). No other Card may rewrite the
        # words a word-choice Card quotes: it is either a second Card for the same
        # Error or one that depends on the gap's gender or form.
        word_choice = WORD_CHOICE_CODE[expected_language]
        gaps = [
            (i, card.quote.strip())
            for i, card in enumerate(analysis.cards, start=1)
            if card.pattern_code == word_choice and card.quote.strip()
        ]
        for i, card in enumerate(analysis.cards, start=1):
            for gap_index, gap in gaps:
                if gap_index == i or gap not in card.quote or gap in card.correction:
                    continue
                failed_checks.append("gap")
                critiques.append(
                    f"Card {i} ('{card.quote}'): it rewrites '{gap}', which already has "
                    f"its own `{word_choice}` card (Card {gap_index}). Keep '{gap}' "
                    "unchanged in this correction, or remove this card if that word "
                    "was its only error."
                )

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
            return {"is_valid": False, "critique": "\n".join(critiques)}

        return {"is_valid": True, "critique": ""}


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

        rejected = not evaluation.is_valid and bool(evaluation.critiques)
        span.set_attribute("ai.iteration", state["iterations"])
        span.set_attribute("ai.is_valid", not rejected)
        span.set_attribute("ai.critiques_count", len(evaluation.critiques))

        if rejected:
            evaluator_rejections.add(
                1, {"check": "semantic", "language": str(language)}
            )
            log.info(
                "evaluator.rejected",
                evaluator="semantic",
                checks=["semantic"],
                critiques_count=len(evaluation.critiques),
                iteration=state["iterations"],
                language=str(language),
            )
            return {"is_valid": False, "critique": "\n".join(evaluation.critiques)}

        return {"is_valid": True, "critique": ""}
