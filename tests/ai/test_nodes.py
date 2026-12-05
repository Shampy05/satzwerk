import pytest

from src.ai.constants import Language, PatternCode
from src.ai.nodes import (
    admissible_critiques,
    deterministic_evaluator,
    generator,
    retry_as_instructed,
    semantic_evaluator,
    without_quoted_gaps,
    without_rejected_cards,
)
from src.ai.schema import (
    Analysis,
    Card,
    CriticRule,
    SemanticCritique,
    SemanticEvaluation,
)
from src.ai.state import Critique, State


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


@pytest.mark.invariant(3)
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


@pytest.mark.invariant(2)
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


@pytest.mark.invariant(4)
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


@pytest.mark.invariant(6)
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


@pytest.mark.invariant(9)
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


@pytest.mark.invariant(9)
def test_evaluator_rejects_a_hypothesis_that_a_card_flags():
    state = _state("Je vais ?à le? marché.", [_A_LE], ["à le"])

    result = deterministic_evaluator(state)

    assert result["is_valid"] is False
    assert "à le" in _messages(result)


@pytest.mark.invariant(9)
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


@pytest.mark.invariant(10)
def test_evaluator_rejects_a_card_that_depends_on_a_vocabulary_gap():
    cards = [GAP, _card("deine parrot", PatternCode.ART_GEN, "dein Papagei")]
    result = deterministic_evaluator(_german(cards))
    assert result["is_valid"] is False
    assert "already has its own `WORTW` card" in _messages(result)


@pytest.mark.invariant(10)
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


CAFE = "Letztes Wochenende geht ich zu ein Café in Berlin."


def test_a_word_order_card_that_moves_nothing_is_rejected(monkeypatch):
    counter = _RecordingCounter()
    monkeypatch.setattr("src.ai.nodes.evaluator_rejections", counter)
    card = _card("geht ich zu ein Café", PatternCode.WO_V2, "gehe ich zu ein Café")
    state = _state(CAFE, [card], [])
    state["language"] = Language.DE

    result = deterministic_evaluator(state)

    assert result["is_valid"] is False
    assert [(c.card, c.check) for c in result["critiques"]] == [(1, "order")]
    assert "moves no word" in _messages(result)
    assert [attrs["check"] for _, attrs in counter.calls] == ["order"]


@pytest.mark.parametrize(
    ("quote", "code", "correction"),
    [
        ("geht ich", PatternCode.V_KONJ, "gehe ich"),
        ("Wochenende geht ich", PatternCode.WO_V2, "Wochenende ich geht"),
        ("ich zu", PatternCode.WO_SEP, "ich zu an"),
    ],
)
def test_the_order_check_passes_moves_and_other_codes(
    quote: str, code: PatternCode, correction: str
):
    state = _state(CAFE, [_card(quote, code, correction)], [])
    state["language"] = Language.DE

    assert deterministic_evaluator(state)["is_valid"] is True


BOOK = "La semaine dernier, j'ai lu la livre."


def test_a_gender_card_that_changes_no_determiner_is_rejected(monkeypatch):
    counter = _RecordingCounter()
    monkeypatch.setattr("src.ai.nodes.evaluator_rejections", counter)
    card = _card("La semaine dernier", PatternCode.FR_GEN, "La semaine dernière")

    result = deterministic_evaluator(_state(BOOK, [card], []))

    assert result["is_valid"] is False
    assert [(c.card, c.check) for c in result["critiques"]] == [(1, "determiner")]
    assert "`FR-ADJ`" in _messages(result)
    assert [attrs["check"] for _, attrs in counter.calls] == ["determiner"]


def test_a_german_gender_card_that_changes_no_article_names_adj_end():
    card = _card("der guter Mann", PatternCode.ART_GEN, "der gute Mann")
    state = _state("Das ist der guter Mann.", [card], [])
    state["language"] = Language.DE

    result = deterministic_evaluator(state)

    assert [(c.card, c.check) for c in result["critiques"]] == [(1, "determiner")]
    assert "`ADJ-END`" in _messages(result)


def test_an_article_card_that_only_elides_names_fr_orth():
    card = _card("Je aime", PatternCode.FR_ART, "J'aime")
    state = _state("Je aime lire.", [card], [])

    result = deterministic_evaluator(state)

    assert [(c.card, c.check) for c in result["critiques"]] == [(1, "determiner")]
    assert "`FR-ORTH`" in _messages(result)


@pytest.mark.parametrize(
    ("quote", "code", "correction"),
    [
        ("la livre", PatternCode.FR_GEN, "le livre"),
        ("La semaine dernier", PatternCode.FR_ADJ, "La semaine dernière"),
    ],
)
def test_the_determiner_check_passes_article_changes_and_other_codes(
    quote: str, code: PatternCode, correction: str
):
    state = _state(BOOK, [_card(quote, code, correction)], [])

    assert deterministic_evaluator(state)["is_valid"] is True


def test_a_french_article_correction_may_say_article():
    card = Card(
        quote="la livre",
        pattern_code=PatternCode.FR_GEN,
        explanation="This noun is masculine, so its definite article changes; check the rule for gender.",
        correction="le livre",
    )
    state = _state("J'ai lu la livre.", [card], [])

    assert deterministic_evaluator(state)["is_valid"] is True


@pytest.mark.invariant(9)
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
    rule: CriticRule,
    card: int | None,
    quote: str = "",
    message: str = "m",
    pattern_code: PatternCode | None = None,
) -> SemanticCritique:
    return SemanticCritique(
        card=card, quote=quote, message=message, rule=rule, pattern_code=pattern_code
    )


def test_only_specific_critic_objections_are_kept():
    draft = "Je vais à le marché et je mange un pomme."
    analysis = Analysis(cards=[_A_LE], confirmed_hypotheses=[])
    evaluation = SemanticEvaluation(
        critiques=[
            _critique(CriticRule.CODE, 1, pattern_code=PatternCode.FR_ART),
            _critique(CriticRule.EXPLANATION, 2),
            _critique(CriticRule.FALSE_POSITIVE, None),
            _critique(CriticRule.MISSED_ERROR, None, "un  pomme"),
            _critique(CriticRule.MISSED_ERROR, None, "à le"),
            _critique(CriticRule.MISSED_ERROR, None, "un pomme"),
        ]
    )

    kept = admissible_critiques(draft, analysis, evaluation, Language.FR)

    assert [(c.card, c.check) for c in kept] == [
        (1, "semantic.code"),
        (None, "semantic.missed_error"),
    ]
    assert "The right code is `FR-ART`." in kept[0].message
    assert "'un pomme'" in kept[1].message


REPAIRS = "Ich hat deine Email über den Repariern bekommt."


@pytest.mark.parametrize(
    "right",
    [None, PatternCode.V_TEMP, PatternCode.FR_CONJ],
    ids=["no code", "the card's own code", "the other language's code"],
)
def test_a_code_objection_must_name_another_code_of_the_draft_language(
    right: PatternCode | None,
):
    card = _card(
        "hat deine Email über den Repariern bekommt",
        PatternCode.V_TEMP,
        "habe deine E-Mail über die Reparaturen bekommen",
    )
    analysis = Analysis(cards=[card], confirmed_hypotheses=[])
    evaluation = SemanticEvaluation(
        critiques=[
            _critique(
                CriticRule.CODE,
                1,
                message="It should be V-TEMP, which matches the error.",
                pattern_code=right,
            )
        ]
    )

    assert admissible_critiques(REPAIRS, analysis, evaluation, Language.DE) == []


def test_a_degraded_analysis_drops_cards_the_critic_found_wrong():
    cards = [
        _card("la marché", PatternCode.FR_GEN, "le marché"),
        _card("je mange", PatternCode.FR_CONJ, "je mangeais"),
        _card("un pomme", PatternCode.FR_GEN, "une pomme"),
        _card("c'est la saison", PatternCode.FR_CEST, "il est la saison"),
        _card("il a allé", PatternCode.FR_AUX, "il est allé"),
        _A_LE,
    ]
    analysis = Analysis(cards=cards, confirmed_hypotheses=["x"])
    critiques = [
        Critique(1, "semantic.false_positive", "this is correct"),
        Critique(2, "semantic.code", "this is tense, not conjugation"),
        Critique(3, "semantic.explanation", "the mechanism is wrong"),
        Critique(4, "semantic.correction", "il est la saison is wrong"),
        Critique(5, "semantic.gap", "depends on a gap"),
    ]

    served = without_rejected_cards(analysis, critiques)

    assert served.cards == cards[4:]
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


COMMUTE = 'Comme les bourgeois avec leurs "flat whites", je prends le bus au boulot.'
QUOTED_GAP = _card("flat whites", PatternCode.FR_LEX, "cafés")


@pytest.mark.invariant(10)
def test_a_quoted_foreign_word_gets_no_word_choice_card():
    other = _card("au boulot", PatternCode.FR_PREP, "pour aller au boulot")
    analysis = Analysis(cards=[QUOTED_GAP, other], confirmed_hypotheses=["x"])

    kept = without_quoted_gaps(COMMUTE, analysis, Language.FR)

    assert kept.cards == [other]
    assert kept.confirmed_hypotheses == ["x"]


def test_an_unquoted_foreign_word_keeps_its_card():
    draft = "Comme les bourgeois avec leurs flat whites, je prends le bus."
    analysis = Analysis(cards=[QUOTED_GAP], confirmed_hypotheses=[])

    assert without_quoted_gaps(draft, analysis, Language.FR).cards == [QUOTED_GAP]


def test_a_grammar_card_inside_a_quotation_is_kept():
    draft = "Il m'a dit « je suis allé à le marché »."
    analysis = Analysis(cards=[_A_LE], confirmed_hypotheses=[])

    assert without_quoted_gaps(draft, analysis, Language.FR).cards == [_A_LE]


def test_a_missed_error_inside_a_quotation_is_ignored():
    analysis = Analysis(cards=[], confirmed_hypotheses=[])
    evaluation = SemanticEvaluation(
        critiques=[_critique(CriticRule.MISSED_ERROR, None, "flat whites")]
    )

    assert admissible_critiques(COMMUTE, analysis, evaluation, Language.FR) == []


class _FakeGenerator:
    def __init__(self, analysis: Analysis) -> None:
        self.analysis = analysis

    async def ainvoke(self, messages):
        return self.analysis


@pytest.mark.invariant(10)
@pytest.mark.asyncio
async def test_the_generator_drops_quoted_gap_cards(monkeypatch):
    monkeypatch.setattr(
        "src.ai.nodes.structured_generator_llm",
        _FakeGenerator(Analysis(cards=[QUOTED_GAP], confirmed_hypotheses=[])),
    )
    state = _state(COMMUTE, [], [])
    state["analysis"] = None
    state["iterations"] = 0

    result = await generator(state)

    assert result["analysis"].cards == []
    assert result["iterations"] == 1


AUTUMN = (
    "L'automn est ma saison preferé principalement parce que le temps est "
    "temperant et les colours sont vibrants."
)
AUTOMN = _card("automn", PatternCode.FR_ORTH, "automne")
PREFERE = _card("preferé", PatternCode.FR_ADJ, "préférée")
COLOURS = _card("colours", PatternCode.FR_LEX, "couleurs")
TEMPERANT = _card("temperant", PatternCode.FR_ORTH, "tempéré")


@pytest.mark.invariant(10)
def test_a_gap_objection_to_a_one_word_word_choice_card_is_ignored():
    analysis = Analysis(cards=[AUTOMN, COLOURS], confirmed_hypotheses=[])
    evaluation = SemanticEvaluation(
        critiques=[_critique(CriticRule.GAP, 2, "colours", "This word is not French.")]
    )

    assert admissible_critiques(AUTUMN, analysis, evaluation, Language.FR) == []


@pytest.mark.invariant(10)
def test_a_gap_objection_to_a_word_choice_card_with_more_words_is_kept():
    card = _card("les colours", PatternCode.FR_LEX, "les couleurs")
    analysis = Analysis(cards=[card], confirmed_hypotheses=[])
    evaluation = SemanticEvaluation(
        critiques=[_critique(CriticRule.GAP, 1, "les colours", "Quote only colours.")]
    )

    kept = admissible_critiques(AUTUMN, analysis, evaluation, Language.FR)

    assert [(c.card, c.check) for c in kept] == [(1, "semantic.gap")]


def test_a_retry_keeps_the_cards_nobody_criticised():
    previous = Analysis(
        cards=[AUTOMN, PREFERE, TEMPERANT, COLOURS], confirmed_hypotheses=[]
    )
    critiques = [Critique(2, "semantic.code", "It is agreement.")]
    retried = Analysis(cards=[PREFERE, COLOURS], confirmed_hypotheses=[])

    result = retry_as_instructed(AUTUMN, previous, critiques, retried)

    assert result.cards == [AUTOMN, PREFERE, TEMPERANT, COLOURS]


def test_a_retry_takes_the_new_version_of_a_criticised_card():
    previous = Analysis(cards=[AUTOMN, PREFERE], confirmed_hypotheses=[])
    fixed = _card("preferé", PatternCode.FR_ADJ, "préférée")
    fixed = fixed.model_copy(update={"explanation": "Agree with saison."})
    critiques = [Critique(2, "semantic.explanation", "Wrong mechanism.")]
    retried = Analysis(cards=[fixed], confirmed_hypotheses=["x"])

    result = retry_as_instructed(AUTUMN, previous, critiques, retried)

    assert result.cards == [AUTOMN, fixed]
    assert result.confirmed_hypotheses == ["x"]


def test_a_retry_drops_a_false_positive_that_comes_back_unchanged():
    tempere = _card("tempéré", PatternCode.FR_ADJ, "tempérée")
    draft = "le temps est tempéré"
    previous = Analysis(cards=[tempere], confirmed_hypotheses=[])
    critiques = [Critique(1, "semantic.false_positive", "temps is masculine.")]
    retried = Analysis(cards=[tempere], confirmed_hypotheses=[])

    assert retry_as_instructed(draft, previous, critiques, retried).cards == []


def test_a_retry_keeps_a_false_positive_it_rewrote():
    tempere = _card("tempéré", PatternCode.FR_ADJ, "tempérée")
    rewritten = _card(
        "le temps est tempéré", PatternCode.FR_ADJ, "le climat est tempéré"
    )
    draft = "le temps est tempéré"
    previous = Analysis(cards=[tempere], confirmed_hypotheses=[])
    critiques = [Critique(1, "semantic.false_positive", "temps is masculine.")]
    retried = Analysis(cards=[rewritten], confirmed_hypotheses=[])

    assert retry_as_instructed(draft, previous, critiques, retried).cards == [rewritten]


def test_a_whole_analysis_critique_keeps_every_card_and_adds_the_missed_one():
    previous = Analysis(cards=[AUTOMN], confirmed_hypotheses=[])
    critiques = [Critique(None, "semantic.missed_error", "Missed error in 'colours'.")]
    retried = Analysis(cards=[AUTOMN, COLOURS], confirmed_hypotheses=[])

    result = retry_as_instructed(AUTUMN, previous, critiques, retried)

    assert result.cards == [AUTOMN, COLOURS]


@pytest.mark.asyncio
async def test_the_generator_holds_a_retry_to_its_instructions(monkeypatch):
    monkeypatch.setattr(
        "src.ai.nodes.structured_generator_llm",
        _FakeGenerator(Analysis(cards=[PREFERE], confirmed_hypotheses=[])),
    )
    state = _state(AUTUMN, [AUTOMN, PREFERE, COLOURS], [])
    state["critiques"] = [Critique(2, "semantic.code", "It is agreement.")]

    result = await generator(state)

    assert result["analysis"].cards == [AUTOMN, PREFERE, COLOURS]


@pytest.mark.parametrize("explanation", ["", "   "])
def test_an_empty_explanation_is_rejected(monkeypatch, explanation: str):
    counter = _RecordingCounter()
    monkeypatch.setattr("src.ai.nodes.evaluator_rejections", counter)
    card = COLOURS.model_copy(update={"explanation": explanation})

    result = deterministic_evaluator(_state(AUTUMN, [card], []))

    assert result["is_valid"] is False
    assert [c.check for c in result["critiques"]] == ["empty"]
    assert [attrs["check"] for _, attrs in counter.calls] == ["empty"]


COLOUR_DRAFT = "Les colours sont vibrants est beaux."


@pytest.mark.invariant(10)
@pytest.mark.parametrize(
    ("rule", "card", "quote", "message"),
    [
        (
            CriticRule.MISSED_ERROR,
            None,
            "vibrants",
            "FR-ADJ : l'adjectif doit s'accorder avec « couleurs ».",
        ),
        (
            CriticRule.MISSED_ERROR,
            None,
            "vibrants",
            "The adjective must agree with the feminine noun Colours.",
        ),
        (
            CriticRule.CORRECTION,
            2,
            "est beaux",
            "The correction should use « belles » to agree with « couleurs ».",
        ),
    ],
)
def test_an_objection_that_hangs_on_a_vocabulary_gap_is_ignored(
    rule, card, quote, message
):
    analysis = Analysis(
        cards=[
            _card("colours", PatternCode.FR_LEX, "couleurs"),
            _card("est beaux", PatternCode.FR_ORTH, "et beaux"),
        ],
        confirmed_hypotheses=[],
    )
    evaluation = SemanticEvaluation(critiques=[_critique(rule, card, quote, message)])

    assert admissible_critiques(COLOUR_DRAFT, analysis, evaluation, Language.FR) == []


def test_an_objection_is_kept_when_no_gap_is_named():
    draft = "Les fleurs sont vibrants est beaux."
    analysis = Analysis(
        cards=[_card("colours", PatternCode.FR_LEX, "couleurs")],
        confirmed_hypotheses=[],
    )
    evaluation = SemanticEvaluation(
        critiques=[
            _critique(
                CriticRule.MISSED_ERROR,
                None,
                "vibrants",
                "The adjective must agree with « fleurs ».",
            )
        ]
    )

    kept = admissible_critiques(draft, analysis, evaluation, Language.FR)

    assert [c.check for c in kept] == ["semantic.missed_error"]


def test_a_gap_objection_may_name_the_gap():
    analysis = Analysis(
        cards=[
            _card("colours", PatternCode.FR_LEX, "couleurs"),
            _card("Les colours", PatternCode.FR_ART, "Les couleurs"),
        ],
        confirmed_hypotheses=[],
    )
    evaluation = SemanticEvaluation(
        critiques=[_critique(CriticRule.GAP, 2, "Les colours", "colours has its card.")]
    )

    kept = admissible_critiques(COLOUR_DRAFT, analysis, evaluation, Language.FR)

    assert [c.check for c in kept] == ["semantic.gap"]
