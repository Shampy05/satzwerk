"""The evaluator loop end to end, with both models replaced by scripted fakes."""

import pytest

from src.ai.constants import Language, PatternCode
from src.ai.graph import graph
from src.ai.schema import (
    Analysis,
    Card,
    CriticRule,
    SemanticCritique,
    SemanticEvaluation,
)
from src.ai.state import State

DRAFT = "Je vais à le marché et la marché est grand."

A_LE = Card(
    quote="à le",
    pattern_code=PatternCode.FR_PREP,
    explanation="This preposition contracts with the masculine article.",
    correction="au",
)
LA_MARCHE = Card(
    quote="la marché",
    pattern_code=PatternCode.FR_GEN,
    explanation="This noun is masculine.",
    correction="le marché",
)
LEAKY = Card(
    quote="grand",
    pattern_code=PatternCode.FR_ADJ,
    explanation="Write grande here.",
    correction="grande",
)


class _Scripted:
    """Returns its outputs in order and records every prompt it was sent."""

    def __init__(self, *outputs) -> None:
        self.outputs = list(outputs)
        self.prompts: list[str] = []

    async def ainvoke(self, messages):
        self.prompts.append(str(messages[-1].content))
        return self.outputs.pop(0)


def _false_positive(card: int) -> SemanticEvaluation:
    return SemanticEvaluation(
        critiques=[
            SemanticCritique(
                card=card,
                quote="la marché",
                message="Correct as written.",
                rule=CriticRule.FALSE_POSITIVE,
                pattern_code=None,
            )
        ]
    )


def _start() -> State:
    return {
        "draft": DRAFT,
        "analysis": None,
        "critiques": [],
        "is_valid": False,
        "iterations": 0,
        "fallback": None,
        "language": Language.FR,
    }


@pytest.fixture
def fakes(monkeypatch):
    def install(generator: _Scripted, critic: _Scripted) -> None:
        monkeypatch.setattr("src.ai.nodes.structured_generator_llm", generator)
        monkeypatch.setattr("src.ai.nodes.structured_critic_llm", critic)
        monkeypatch.setattr("src.ai.edges.settings.AI_MAX_ITERATIONS", 3)

    return install


@pytest.mark.asyncio
async def test_a_critique_is_fixed_on_the_next_pass(fakes):
    generator = _Scripted(
        Analysis(cards=[A_LE, LA_MARCHE], confirmed_hypotheses=[]),
        Analysis(cards=[A_LE], confirmed_hypotheses=[]),
    )
    critic = _Scripted(_false_positive(2), SemanticEvaluation(critiques=[]))
    fakes(generator, critic)

    final = await graph.ainvoke(_start())

    assert final["is_valid"] is True
    assert final["iterations"] == 2
    assert "Keep these cards exactly as they are: Card 1." in generator.prompts[1]


@pytest.mark.asyncio
async def test_the_last_exact_valid_result_survives_a_later_exact_failure(fakes):
    generator = _Scripted(
        Analysis(cards=[A_LE, LA_MARCHE], confirmed_hypotheses=[]),
        Analysis(cards=[LEAKY], confirmed_hypotheses=[]),
        Analysis(cards=[LEAKY], confirmed_hypotheses=[]),
    )
    critic = _Scripted(_false_positive(2))
    fakes(generator, critic)

    final = await graph.ainvoke(_start())

    assert final["is_valid"] is False
    assert final["iterations"] == 3
    assert final["fallback"] == Analysis(cards=[A_LE], confirmed_hypotheses=[])


@pytest.mark.asyncio
async def test_a_retry_that_returns_only_the_fixed_card_keeps_the_others(fakes):
    fixed = LA_MARCHE.model_copy(update={"explanation": "Marché is masculine."})
    generator = _Scripted(
        Analysis(cards=[A_LE, LA_MARCHE], confirmed_hypotheses=[]),
        Analysis(cards=[fixed], confirmed_hypotheses=[]),
    )
    explanation = SemanticEvaluation(
        critiques=[
            SemanticCritique(
                card=2,
                quote="la marché",
                message="The mechanism is wrong.",
                rule=CriticRule.EXPLANATION,
                pattern_code=None,
            )
        ]
    )
    critic = _Scripted(explanation, SemanticEvaluation(critiques=[]))
    fakes(generator, critic)

    final = await graph.ainvoke(_start())

    assert final["is_valid"] is True
    assert final["analysis"].cards == [A_LE, fixed]
