import pytest

from src.ai.constants import Language, PatternCode
from src.ai.nodes import (
    admissible_critiques,
    deterministic_evaluator,
    semantic_evaluator,
    without_false_positives,
)
from src.ai.prompts import build_generator_messages
from src.ai.schema import (
    Analysis,
    Card,
    CriticRule,
    SemanticCritique,
    SemanticEvaluation,
)
from src.ai.state import Critique, State
from src.ai.utils import (
    hypothesis_markers,
    leaked_words,
    locate_sentence,
    split_sentences,
)


def _messages(result: dict) -> str:
    return "\n".join(c.message for c in result["critiques"])


def test_evaluator_passes_valid_card():
    card = Card(
        quote="zu den Bahnhof",
        pattern_code=PatternCode.KAS_PREP,
        explanation="Nach festen Präpositionen verlangt das Nomen den Dativ.",
        correction="zum Bahnhof",
    )
    state: State = {
        "draft": "Ich gehe zu den Bahnhof.",
        "analysis": Analysis(cards=[card], confirmed_hypotheses=[]),
        "critiques": [],
        "is_valid": False,
        "iterations": 0,
    }

    result = deterministic_evaluator(state)
    assert result["is_valid"] is True
    assert result["critiques"] == []


def test_evaluator_catches_non_verbatim_quote():
    card = Card(
        quote="zu dem Bahnhof",
        pattern_code=PatternCode.KAS_PREP,
        explanation="Dativ ist erforderlich.",
        correction="zum Bahnhof",
    )
    state: State = {
        "draft": "Ich gehe zu den Bahnhof.",
        "analysis": Analysis(cards=[card], confirmed_hypotheses=[]),
        "critiques": [],
        "is_valid": False,
        "iterations": 0,
    }

    result = deterministic_evaluator(state)
    assert result["is_valid"] is False
    assert "not found verbatim" in _messages(result)


def test_evaluator_catches_leaked_correction():
    card = Card(
        quote="zu den Bahnhof",
        pattern_code=PatternCode.KAS_PREP,
        explanation="Du musst stattdessen zum Bahnhof verwenden.",
        correction="zum Bahnhof",
    )
    state: State = {
        "draft": "Ich gehe zu den Bahnhof.",
        "analysis": Analysis(cards=[card], confirmed_hypotheses=[]),
        "critiques": [],
        "is_valid": False,
        "iterations": 0,
    }

    result = deterministic_evaluator(state)
    assert result["is_valid"] is False
    assert "gives the answer away: it contains 'zum'" in _messages(result)


def test_evaluator_catches_noop_correction():
    card = Card(
        quote="zu den Bahnhof",
        pattern_code=PatternCode.KAS_PREP,
        explanation="Hier liegt ein Fehler vor.",
        correction="zu den Bahnhof",
    )
    state: State = {
        "draft": "Ich gehe zu den Bahnhof.",
        "analysis": Analysis(cards=[card], confirmed_hypotheses=[]),
        "critiques": [],
        "is_valid": False,
        "iterations": 0,
    }

    result = deterministic_evaluator(state)
    assert result["is_valid"] is False
    assert "identical to the quote" in _messages(result)


def test_evaluator_accumulates_critiques_across_cards():
    card1 = Card(
        quote="halluziniert",
        pattern_code=PatternCode.ORTH,
        explanation="Rechtschreibung anpassen.",
        correction="richtig",
    )
    card2 = Card(
        quote="zu den Bahnhof",
        pattern_code=PatternCode.KAS_PREP,
        explanation="Nimm zum Bahnhof.",
        correction="zum Bahnhof",
    )
    state: State = {
        "draft": "Ich gehe zu den Bahnhof.",
        "analysis": Analysis(cards=[card1, card2], confirmed_hypotheses=[]),
        "critiques": [],
        "is_valid": False,
        "iterations": 0,
    }

    result = deterministic_evaluator(state)
    assert result["is_valid"] is False
    assert {c.card for c in result["critiques"]} == {1, 2}


def test_split_sentences_ignores_inline_hypothesis_markers():
    draft = "Ich gehe ?zu den? Bahnhof, weil ich habe keine Zeit. Morgen bleibe ich zu Hause!"
    sentences = split_sentences(draft)
    assert len(sentences) == 2
    assert sentences[0] == "Ich gehe ?zu den? Bahnhof, weil ich habe keine Zeit."
    assert sentences[1] == "Morgen bleibe ich zu Hause!"


def test_locate_sentence_with_inline_markers_and_multiple_sentences():
    draft = "Ich gehe ?zu den? Bahnhof, weil ich habe keine Zeit. Gestern ich habe gearbeitet."
    assert locate_sentence(draft, "?zu den? Bahnhof") == 0
    assert locate_sentence(draft, "weil ich habe keine Zeit") == 0
    assert locate_sentence(draft, "Gestern ich habe") == 1


@pytest.mark.parametrize("space", [" ", " ", " "])
def test_split_sentences_handles_french_spaced_question_marks(space):
    draft = f"Tu viens{space}? Je pense ?que? oui. Pourquoi{space}? Je ne sais pas."
    assert split_sentences(draft) == [
        f"Tu viens{space}?",
        "Je pense ?que? oui.",
        f"Pourquoi{space}?",
        "Je ne sais pas.",
    ]


def test_split_sentences_spaced_question_mark_before_marker_in_next_sentence():
    draft = "Tu viens ? ?Où? vas-tu demain."
    assert split_sentences(draft) == ["Tu viens ?", "?Où? vas-tu demain."]


def test_locate_sentence_with_french_spaced_question_marks():
    draft = "Tu viens ? Je pense ?que? oui. Il est parti."
    assert locate_sentence(draft, "?que? oui") == 1
    assert locate_sentence(draft, "Il est parti") == 2


def test_evaluator_passes_valid_french_card():
    card = Card(
        quote="?à le? cinéma",
        pattern_code=PatternCode.FR_PREP,
        explanation="The preposition 'à' must contract with the masculine singular definite article.",
        correction="au cinéma",
    )
    state: State = {
        "draft": "Je vais ?à le? cinéma ce soir.",
        "analysis": Analysis(cards=[card], confirmed_hypotheses=[]),
        "critiques": [],
        "is_valid": False,
        "iterations": 0,
        "language": Language.FR,
    }

    result = deterministic_evaluator(state)
    assert result["is_valid"] is True
    assert result["critiques"] == []


def test_evaluator_rejects_cross_language_taxonomy_code():
    card = Card(
        quote="?à le? cinéma",
        pattern_code=PatternCode.KAS_PREP,
        explanation="The preposition 'à' must contract with the masculine singular definite article.",
        correction="au cinéma",
    )
    state: State = {
        "draft": "Je vais ?à le? cinéma ce soir.",
        "analysis": Analysis(cards=[card], confirmed_hypotheses=[]),
        "critiques": [],
        "is_valid": False,
        "iterations": 0,
        "language": Language.FR,
    }

    result = deterministic_evaluator(state)
    assert result["is_valid"] is False
    assert "belongs to language 'de'" in _messages(result)


class _RecordingCounter:
    def __init__(self) -> None:
        self.calls: list[tuple[int, dict]] = []

    def add(self, amount: int, attributes: dict) -> None:
        self.calls.append((amount, attributes))


def test_evaluator_records_one_rejection_per_failed_check(monkeypatch):
    counter = _RecordingCounter()
    monkeypatch.setattr("src.ai.nodes.evaluator_rejections", counter)

    leaky = Card(
        quote="zu den Bahnhof",
        pattern_code=PatternCode.KAS_PREP,
        explanation="Schreib zum Bahnhof.",
        correction="zum Bahnhof",
    )
    wrong_language_noop = Card(
        quote="Ich gehe",
        pattern_code=PatternCode.FR_PREP,
        explanation="Irrelevant.",
        correction="Ich gehe",
    )
    state: State = {
        "draft": "Ich gehe zu den Bahnhof.",
        "analysis": Analysis(
            cards=[leaky, wrong_language_noop], confirmed_hypotheses=[]
        ),
        "critiques": [],
        "is_valid": False,
        "iterations": 1,
    }

    result = deterministic_evaluator(state)

    assert result["is_valid"] is False
    assert sorted(attrs["check"] for _, attrs in counter.calls) == [
        "language",
        "leak",
        "noop",
    ]
    assert all(amount == 1 for amount, _ in counter.calls)
    assert {attrs["language"] for _, attrs in counter.calls} == {"de"}


def test_valid_evaluation_records_no_rejections(monkeypatch):
    counter = _RecordingCounter()
    monkeypatch.setattr("src.ai.nodes.evaluator_rejections", counter)
    card = Card(
        quote="zu den Bahnhof",
        pattern_code=PatternCode.KAS_PREP,
        explanation="Nach festen Präpositionen verlangt das Nomen den Dativ.",
        correction="zum Bahnhof",
    )
    state: State = {
        "draft": "Ich gehe zu den Bahnhof.",
        "analysis": Analysis(cards=[card], confirmed_hypotheses=[]),
        "critiques": [],
        "is_valid": False,
        "iterations": 1,
    }

    assert deterministic_evaluator(state)["is_valid"] is True
    assert counter.calls == []


def _state(draft: str, cards: list[Card], confirmed: list[str]) -> State:
    return {
        "draft": draft,
        "analysis": Analysis(cards=cards, confirmed_hypotheses=confirmed),
        "critiques": [],
        "is_valid": False,
        "iterations": 1,
        "language": Language.FR,
    }


_A_LE = Card(
    quote="à le",
    pattern_code=PatternCode.FR_PREP,
    explanation="This preposition contracts with the masculine article.",
    correction="au",
)


def test_hypothesis_markers_returns_the_marked_phrases():
    assert hypothesis_markers(
        "Je parle ?au professeur? et ?à le? chef. Tu viens ?"
    ) == [
        "au professeur",
        "à le",
    ]


def test_evaluator_rejects_a_confirmed_hypothesis_the_learner_never_marked(
    monkeypatch,
):
    counter = _RecordingCounter()
    monkeypatch.setattr("src.ai.nodes.evaluator_rejections", counter)
    state = _state("Hier je suis allé à le marché.", [_A_LE], ["à le marché"])

    result = deterministic_evaluator(state)

    assert result["is_valid"] is False
    assert "à le marché" in _messages(result)
    assert [attrs["check"] for _, attrs in counter.calls] == ["hypothesis"]


def test_evaluator_rejects_a_hypothesis_that_a_card_flags():
    state = _state("Je vais ?à le? marché.", [_A_LE], ["à le"])

    result = deterministic_evaluator(state)

    assert result["is_valid"] is False
    assert "à le" in _messages(result)


@pytest.mark.parametrize("confirmed", [["au professeur"], [" au  professeur "]])
def test_evaluator_accepts_a_marked_correct_hypothesis(confirmed: list[str]):
    state = _state(
        "Je parle ?au professeur? parce que j'ai une question.", [], confirmed
    )

    result = deterministic_evaluator(state)

    assert result["is_valid"] is True


def _card(quote: str, code: PatternCode, correction: str) -> Card:
    return Card(
        quote=quote,
        pattern_code=code,
        explanation="Look at this part again.",
        correction=correction,
    )


PARROT = "Ich denke, dass deine parrot einen Spy könnte sein."
GAP = _card("parrot", PatternCode.WORTW, "Papagei")


def _german(cards: list[Card]) -> State:
    state = _state(PARROT, cards, [])
    state["language"] = Language.DE
    return state


def test_evaluator_rejects_a_card_that_depends_on_a_vocabulary_gap():
    cards = [GAP, _card("deine parrot", PatternCode.ART_GEN, "dein Papagei")]
    result = deterministic_evaluator(_german(cards))
    assert result["is_valid"] is False
    assert "already has its own `WORTW` card" in _messages(result)


def test_evaluator_rejects_a_second_word_choice_card_for_the_same_gap():
    draft = "Hier, j'ai vu un squirrel dans le parc."
    cards = [
        _card("squirrel", PatternCode.FR_LEX, "écureuil"),
        _card("j'ai vu un squirrel", PatternCode.FR_LEX, "j'ai vu un écureuil"),
    ]
    assert deterministic_evaluator(_state(draft, cards, []))["is_valid"] is False


def test_evaluator_accepts_another_error_that_keeps_the_gap_word():
    cards = [
        GAP,
        _card("einen Spy könnte sein", PatternCode.WO_VF, "einen Spy sein könnte"),
    ]
    assert deterministic_evaluator(_german(cards))["is_valid"] is True


def test_a_french_article_correction_may_say_article():
    card = Card(
        quote="la livre",
        pattern_code=PatternCode.FR_GEN,
        explanation="This noun is masculine, so its definite article changes; check the rule for gender.",
        correction="le livre",
    )
    state = _state("J'ai lu la livre.", [card], [])

    assert deterministic_evaluator(state)["is_valid"] is True


def test_a_leak_of_one_added_word_is_caught():
    card = Card(
        quote="weil ich bin müde",
        pattern_code=PatternCode.WO_VF,
        explanation="After weil, 'bin' goes last: weil ich müde bin.",
        correction="weil ich müde bin",
    )
    assert leaked_words(card.quote, card.correction, card.explanation) == [
        "weil ich müde bin"
    ]


@pytest.mark.parametrize(
    ("explanation", "leaked"),
    [
        ("In a clause with weil, the finite verb moves to the end.", []),
        ("Write it as: Weil ich müde bin.", ["weil ich müde bin"]),
    ],
)
def test_a_reorder_checks_the_whole_correction(explanation: str, leaked: list[str]):
    assert leaked_words("weil ich bin müde", "weil ich müde bin", explanation) == leaked


@pytest.mark.parametrize(
    ("explanation", "leaked"),
    [
        ("Country names like deutschland start with a capital.", []),
        ("Write Deutschland.", ["Deutschland"]),
    ],
)
def test_a_change_of_case_checks_the_correction_case_sensitively(
    explanation: str, leaked: list[str]
):
    assert leaked_words("deutschland", "Deutschland", explanation) == leaked


def test_an_added_word_is_matched_as_a_whole_word():
    assert leaked_words("zu dem", "zum", "Some prepositions merge: zumal...") == []
    assert leaked_words("zu dem", "zum", "Use zum here.") == ["zum"]


def test_an_uncovered_hypothesis_is_rejected(monkeypatch):
    counter = _RecordingCounter()
    monkeypatch.setattr("src.ai.nodes.evaluator_rejections", counter)
    state = _state("Je parle ?au professeur? demain.", [], [])

    result = deterministic_evaluator(state)

    assert result["is_valid"] is False
    assert "'?au professeur?'" in _messages(result)
    assert [attrs["check"] for _, attrs in counter.calls] == ["coverage"]


def test_a_card_that_overlaps_a_hypothesis_covers_it():
    card = Card(
        quote="vais ?à le",
        pattern_code=PatternCode.FR_PREP,
        explanation="This preposition contracts with the masculine article.",
        correction="vais au",
    )
    state = _state("Je vais ?à le marché? demain.", [card], [])

    assert deterministic_evaluator(state)["is_valid"] is True


def _critique(
    rule: CriticRule, card: int | None, quote: str = "", message: str = "m"
) -> SemanticCritique:
    return SemanticCritique(card=card, quote=quote, message=message, rule=rule)


def test_only_specific_critic_objections_are_kept():
    draft = "Je vais à le marché et je mange un pomme."
    analysis = Analysis(cards=[_A_LE], confirmed_hypotheses=[])
    evaluation = SemanticEvaluation(
        critiques=[
            _critique(CriticRule.CODE, 1),
            _critique(CriticRule.EXPLANATION, 2),
            _critique(CriticRule.FALSE_POSITIVE, None),
            _critique(CriticRule.MISSED_ERROR, None, "un  pomme"),
            _critique(CriticRule.MISSED_ERROR, None, "à le"),
            _critique(CriticRule.MISSED_ERROR, None, "un pomme"),
        ]
    )

    kept = admissible_critiques(draft, analysis, evaluation)

    assert [(c.card, c.check) for c in kept] == [
        (1, "semantic.code"),
        (None, "semantic.missed_error"),
    ]
    assert "'un pomme'" in kept[1].message


def test_a_degraded_analysis_drops_only_false_positives():
    other = _card("la marché", PatternCode.FR_GEN, "le marché")
    analysis = Analysis(cards=[_A_LE, other], confirmed_hypotheses=["x"])
    critiques = [
        Critique(1, "semantic.code", "wrong code"),
        Critique(2, "semantic.false_positive", "this is correct"),
    ]

    served = without_false_positives(analysis, critiques)

    assert served.cards == [_A_LE]
    assert served.confirmed_hypotheses == ["x"]


class _FakeCritic:
    def __init__(self, evaluation: SemanticEvaluation) -> None:
        self.evaluation = evaluation

    async def ainvoke(self, messages):
        return self.evaluation


@pytest.mark.asyncio
async def test_a_critic_rejection_leaves_a_fallback(monkeypatch):
    counter = _RecordingCounter()
    monkeypatch.setattr("src.ai.nodes.evaluator_rejections", counter)
    monkeypatch.setattr(
        "src.ai.nodes.structured_critic_llm",
        _FakeCritic(
            SemanticEvaluation(
                critiques=[_critique(CriticRule.FALSE_POSITIVE, 1, "à le")]
            )
        ),
    )
    state = _state("Je vais à le marché.", [_A_LE], [])

    result = await semantic_evaluator(state)

    assert result["is_valid"] is False
    assert result["fallback"] == Analysis(cards=[], confirmed_hypotheses=[])
    assert [attrs["check"] for _, attrs in counter.calls] == ["semantic.false_positive"]


@pytest.mark.asyncio
async def test_an_inadmissible_critique_does_not_reject(monkeypatch):
    monkeypatch.setattr(
        "src.ai.nodes.structured_critic_llm",
        _FakeCritic(
            SemanticEvaluation(
                critiques=[_critique(CriticRule.MISSED_ERROR, None, "not in draft")]
            )
        ),
    )
    state = _state("Je vais à le marché.", [_A_LE], [])

    assert (await semantic_evaluator(state))["is_valid"] is True


def _retry_text(previous: Analysis, critiques: list[Critique]) -> str:
    messages = build_generator_messages(
        draft="Je vais à le marché.",
        critiques=critiques,
        previous_analysis=previous,
        language=Language.FR,
    )
    return str(messages[1].content)


def test_a_retry_after_zero_cards_still_sends_the_critique():
    text = _retry_text(
        Analysis(cards=[], confirmed_hypotheses=[]),
        [Critique(None, "semantic.missed_error", "Missed error in 'à le': FR-PREP")],
    )

    assert "(no cards)" in text
    assert "Missed error in 'à le'" in text


def test_a_retry_names_the_cards_to_keep():
    other = _card("la marché", PatternCode.FR_GEN, "le marché")
    text = _retry_text(
        Analysis(cards=[_A_LE, other], confirmed_hypotheses=[]),
        [Critique(2, "semantic.code", "Use FR-GEN's sibling code.")],
    )

    assert "Keep these cards exactly as they are: Card 1." in text
    assert "Card 2 ('la marché'):\n  - Use FR-GEN's sibling code." in text
