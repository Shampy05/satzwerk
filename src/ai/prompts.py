from typing import NamedTuple

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage

from src.ai.constants import (
    LANGUAGE_NAMES,
    TASK_LENGTH_WORDS,
    TAXONOMY,
    TEXT_TYPE_BRIEFS,
    TEXT_TYPE_NAMES,
    WORD_CHOICE_CODE,
    CEFRLevel,
    Language,
    PatternCode,
    TaskLength,
    TextType,
    taxonomy_prompt_block,
)
from src.ai.schema import Analysis, CriticRule
from src.ai.state import Critique

_LANGUAGE_SPECIFIC_RULES: dict[Language, str] = {
    Language.DE: (
        "   - Important: Subordinate clauses ('weil', 'dass', 'wenn', 'ob') where the finite verb is not at the end are ALWAYS `WO-VF` (never `V-TEMP`).\n"
        "   - Fixed-case preposition errors (e.g. 'zu den' instead of 'zum') are ALWAYS `KAS-PREP`.\n"
    ),
    Language.FR: (
        "   - Important: Mandatory preposition+article contraction errors (e.g. 'à le' instead of 'au', 'de le' instead of 'du') and place prepositions are ALWAYS `FR-PREP`.\n"
        "   - Auxiliary choice in compound tenses (using 'avoir' instead of 'être' with motion/reflexive verbs like 'je suis allé') is ALWAYS `FR-AUX`, whereas past participle spelling/agreement is `FR-PP`.\n"
        "   - Subjunctive mood required after expressions like 'il faut que', 'bien que', 'vouloir que' is ALWAYS `FR-SUBJ`.\n"
        "   - Conditional / si-clause tense errors (e.g. 'si j'aurais' instead of 'si j'avais') are ALWAYS `FR-COND`.\n"
        "   - A missing or wrong written plural on a noun, or a determiner whose number doesn't match its noun (e.g. 'les enfant', 'des chevals'), is ALWAYS `FR-PL`; `FR-GEN` is for gender only, and a wrong verb ending (e.g. 'ils mange') is `FR-CONJ`. An adjective that doesn't agree in number (e.g. 'les enfants sont content') stays `FR-ADJ`, and a past participle that doesn't agree stays `FR-PP`.\n"
        "   - Choosing 'il/elle est' where 'c'est' is required, or the reverse (e.g. 'il est un bon ami', 'c'est médecin'), is ALWAYS `FR-CEST`. 'c'est' + masculine adjective referring to a situation or idea ('c'est génial', 'c'est difficile de…', 'c'est intéressant' about a film) is CORRECT: only flag 'c'est' + adjective when it describes a specific person or thing just named.\n"
    ),
}

_LANGUAGE_HYPOTHESIS_EXAMPLES: dict[Language, tuple[str, str]] = {
    Language.DE: ("?zu den?", "Ich helfe ?dem Mann?."),
    Language.FR: ("?à le?", "Je parle ?au professeur?."),
}


_LANGUAGE_LOANWORD_EXAMPLES: dict[Language, str] = {
    Language.DE: "'das Handy', 'der Computer', 'das Team'",
    Language.FR: "'le week-end', 'le parking', 'le sandwich'",
}

_LANGUAGE_GAP_EXAMPLES: dict[Language, tuple[str, str, str, str, str]] = {
    Language.DE: (
        "Ich habe einen parrot.",
        "parrot",
        "Papagei",
        "einen parrot",
        "einen Papagei",
    ),
    Language.FR: (
        "J'ai vu un squirrel.",
        "squirrel",
        "écureuil",
        "un squirrel",
        "un écureuil",
    ),
}


class ExplanationExample(NamedTuple):
    """One Card's L4 written two ways: restating its category, and about its own words."""

    quote: str
    pattern_code: PatternCode
    correction: str
    generic: str
    specific: str


_LANGUAGE_EXPLANATION_EXAMPLES: dict[Language, tuple[ExplanationExample, ...]] = {
    Language.DE: (
        ExplanationExample(
            quote="der Mädchen",
            pattern_code=PatternCode.ART_GEN,
            correction="das Mädchen",
            generic="The article must match the gender of the noun.",
            specific="*Mädchen* is neuter (every noun ending in -chen is), so the article in front of it has to change.",
        ),
        ExplanationExample(
            quote="er gehen",
            pattern_code=PatternCode.V_KONJ,
            correction="er geht",
            generic="The verb ending must match the subject.",
            specific="The subject *er* is one person, third person, but *gehen* still has its infinitive ending.",
        ),
    ),
    Language.FR: (
        ExplanationExample(
            quote="la problème",
            pattern_code=PatternCode.FR_GEN,
            correction="le problème",
            generic="The article must match the noun's gender.",
            specific="*problème* is masculine even though it ends in -e, so the article in front of it has to change.",
        ),
        ExplanationExample(
            quote="e",
            pattern_code=PatternCode.FR_ORTH,
            correction="et",
            generic="There is a spelling mistake. Check the spelling of your words.",
            specific="*e* is not a word on its own here: the word that joins the two things you list is missing a letter.",
        ),
    ),
}


def _explanation_rule(language: Language) -> str:
    examples = "".join(
        f"   - Quote '{e.quote}' ({e.pattern_code.value}). "
        f"WRONG, it only repeats the category: '{e.generic}' "
        f"RIGHT: '{e.specific}'\n"
        for e in _LANGUAGE_EXPLANATION_EXAMPLES[language]
    )
    return (
        "- L4 is about THIS error, not its category: the learner has already read the pattern's name and its one-line rule "
        "before they open the Explanation, so never restate the rule or tell them to 'check' something.\n"
        "   - Name the word in their sentence that triggers the rule (the noun whose gender decides the article, "
        "the subject the verb agrees with, the vowel that forces elision, the conjunction that sends the verb to the end), "
        "quoting their own words in *asterisks*.\n"
        "   - Say what kind of change is needed (a letter added or dropped, an ending changed, a word swapped or moved) "
        "without writing the new form. Name one kind of change and stop: if the learner could copy the corrected form "
        "from your sentence without thinking (which letter goes, where the apostrophe goes), it says too much.\n"
        f"{examples}"
    )


_LANGUAGE_TASK_EXAMPLES: dict[Language, tuple[str, str]] = {
    Language.DE: (
        "with der/die/das (e.g. 'der Nachbar', 'das Paket')",
        (
            "   - Verb-final after a conjunction: name the conjunction (*weil*, *dass*, *wenn*).\n"
            "   - Separable verbs: name a verb that really is separable, in the infinitive (*anrufen*, *einkaufen*, *aufräumen*).\n"
            "   - Reflexive verbs: name the verb without *sich* (*beeilen*, *freuen*).\n"
            "   - Article/gender, plurals, adjective endings: ask them to mention or describe two or three everyday things "
            "they already know the words for, of a kind that fits the situation but is not in the word bank "
            "(vary it: clothes, furniture, food, things in a bag, a room, a shop window), with no trigger word.\n"
            "   - Case and prepositions: ask who gives, helps or thanks whom, or where something is or goes.\n"
            "   - Tense: set the time frame (what happened yesterday).\n"
        ),
    ),
    Language.FR: (
        "with le/la, or with l' plus (m.)/(f.) (e.g. 'le voisin', 'l'immeuble (m.)')",
        (
            "   - Negation, relative clauses, subjunctive: name the trigger (*jamais*, *rien*, *dont*, *il faut que*).\n"
            "   - Reflexive verbs: name the verb without *se* (*reposer*, *dépêcher*).\n"
            "   - Gender/articles, plurals, adjective agreement: ask them to mention or describe two or three everyday things "
            "they already know the words for, of a kind that fits the situation but is not in the word bank "
            "(vary it: clothes, furniture, food, things in a bag, a room, a shop window), with no trigger word.\n"
            "   - Verb + infinitive, prepositions: name the verb alone (*commencer*, *oublier*), never its preposition.\n"
            "   - Passé composé vs imparfait: ask what happened and what it was like at the time.\n"
        ),
    ),
}


def _vocabulary_gap_rule(language: Language) -> str:
    lang_name = LANGUAGE_NAMES[language]
    code = WORD_CHOICE_CODE[language].value
    draft, gap, word, wrong_quote, wrong_correction = _LANGUAGE_GAP_EXAMPLES[language]
    return (
        f"Step 0, before anything else: find Vocabulary Gaps. A Vocabulary Gap is a word that is not {lang_name} "
        f"(usually English), written because the learner didn't know the {lang_name} word.\n"
        f"   - Each gap gets exactly ONE card: `quote` is the foreign word alone, `pattern_code` is `{code}`, "
        f"and `correction` is the {lang_name} word.\n"
        "   - Its gender, number and case are unknown, so NO other card may be about the article, adjective ending, "
        "pronoun or agreement that goes with it.\n"
        f"   - Example: in '{draft}' the only card for the gap is quote '{gap}' -> correction '{word}' ({code}). "
        f"WRONG: quote '{wrong_quote}' -> '{wrong_correction}' with any other code.\n"
        "   - Every foreign word is its own gap with its own card; never translate one inside another card. "
        "A card for another error whose quote includes a gap word keeps that word unchanged in its correction.\n"
        "   - Every other error in the draft still gets its own card as usual.\n"
        f"   - Loanwords listed in a standard {lang_name} dictionary (e.g. {_LANGUAGE_LOANWORD_EXAMPLES[language]}) "
        f"and proper names are {lang_name}, never Vocabulary Gaps.\n"
        '   - A foreign word or phrase inside quotation marks ("...", « ... », „...“) is a deliberate quotation, '
        "never a Vocabulary Gap: give it no card, and no card may correct it.\n\n"
    )


def get_system_prompt(language: Language = Language.DE) -> str:
    lang_name = LANGUAGE_NAMES[language]
    err_hyp, ok_hyp = _LANGUAGE_HYPOTHESIS_EXAMPLES[language]
    return (
        f"You are a {lang_name} SLA syntax analyser. Given a learner's draft, produce error cards.\n\n"
        f"{_vocabulary_gap_rule(language)}"
        "Then give every other error a card with:\n"
        "1. quote (L2): The exact broken phrase/clause from the learner's draft (never quote the entire multi-clause sentence if only a phrase is wrong).\n"
        "2. pattern_code (L3): Exactly ONE pattern code chosen from the taxonomy below.\n"
        f"{_LANGUAGE_SPECIFIC_RULES[language]}"
        f"3. explanation (L4): A concise description in English of the grammar mechanism. It MUST NEVER contain a {lang_name} word that `correction` (L5) adds to `quote`, nor the corrected phrase itself.\n"
        f"4. correction (L5): The corrected {lang_name} words replacing `quote`.\n\n"
        "Pedagogical Guidelines:\n"
        "- Clause-by-Clause Comprehensive Scan: Inspect EVERY clause in the draft (both main clauses and subordinate clauses). You MUST generate a separate card for EVERY error in the draft. Never stop after checking only a '?' marker!\n"
        "- Clean Drafts: If the learner's draft is already 100% grammatically correct, return an empty cards list (`cards: []`). Do NOT invent errors where none exist.\n"
        "- Zero Answer Leaks in L4: Write `explanation` in English describing the grammar mechanism the learner must apply. Never write the corrected form, its new words or its new word order inside `explanation`.\n"
        f"{_explanation_rule(language)}"
        "- CEFR Scaffolding: If a Learner Target CEFR Level is specified, calibrate explanation (L4) wording to be clear and accessible to a learner at that level.\n"
        "- Inline Hypothesis Markers (?):\n"
        f"  Learners mark uncertain words with inline '?' (e.g. '{err_hyp}').\n"
        f"  * If an inline hypothesis contains a real error (e.g. '{err_hyp}'), create an error card for it (so `confirmed_hypotheses` stays `[]`) AND still check the rest of the draft for other unmarked errors!\n"
        f"  * If an inline hypothesis is ALREADY CORRECT (e.g. in '{ok_hyp}'), do NOT create an error card for it; add the correct phrase to `confirmed_hypotheses`.\n"
        "  * `confirmed_hypotheses` holds ONLY phrases the learner wrapped in '?...?', copied without the '?'s. Never add unmarked words. A draft without '?...?' markers always has `confirmed_hypotheses: []`.\n"
        "- No Stylistic Overcorrection: Only flag genuine grammatical, morphosyntactic, or orthographic "
        f"errors in standard written {lang_name}. Never correct grammatically valid phrasing purely for stylistic preference.\n\n"
        "Allowed Pattern Taxonomy (L3):\n"
        f"{taxonomy_prompt_block(language)}"
    )


def get_critic_system_prompt(language: Language = Language.DE) -> str:
    lang_name = LANGUAGE_NAMES[language]
    code = WORD_CHOICE_CODE[language].value
    gap_draft, gap, word, wrong_quote, wrong_correction = _LANGUAGE_GAP_EXAMPLES[
        language
    ]
    return (
        f"You are a Senior {lang_name} SLA Pedagogical Critic. Verify the AI-generated error cards against the learner's draft.\n\n"
        f"Check ONLY these {len(CriticRule)} rules. Report each violation as one critique with its card number, the exact draft words it is about, "
        "a message and its rule. If there are no violations, return `critiques: []`.\n\n"
        "Be precise rather than thorough: only report a violation you are sure of. "
        "A card that wrongly flags correct text teaches the learner that correct "
        f"{lang_name} is wrong, which is worse than a missed error.\n\n"
        "1. `code`: the card's pattern code does not match the error between its Quote and Correction. "
        "Put the right code from the taxonomy below in `pattern_code`. If that is the code the card already has, "
        "the code is right and this is not a violation. Leave `pattern_code` null for every other rule.\n\n"
        f"2. `false_positive`: the card's Quote is already valid standard written {lang_name}, "
        "and the card only changes style or wording. Do not use this when the error is real but the code, explanation or correction is wrong.\n\n"
        "3. `missed_error`: a clear grammatical error in the draft that no card covers. "
        "Use `card: null`, copy the words containing the error character for character into `quote`, "
        "and name its pattern code in the message. If you cannot quote it exactly, do not report it. "
        f"An article or adjective that agrees with a word that is not {lang_name} is never a missed error: "
        "its right form depends on a word the learner doesn't know yet.\n\n"
        f"4. `gap`: a Vocabulary Gap handled wrongly. A word that is not {lang_name} (usually English) must have exactly one `{code}` card quoting that word alone. "
        f"A card about the article, ending or agreement that goes with it is a violation (e.g. in '{gap_draft}', quote '{wrong_quote}' -> '{wrong_correction}' is a violation; "
        f"quote '{gap}' -> '{word}' as `{code}` is right). "
        f"Loanwords listed in a standard {lang_name} dictionary, proper names and foreign words the learner put inside quotation marks are not Vocabulary Gaps; "
        "a missing card for a quoted foreign word is never a violation.\n\n"
        "5. `explanation`: the card's Explanation describes the wrong grammar mechanism for this error, "
        "or gives the Correction away by paraphrasing it (spelling out the corrected form, its ending or the new word order) "
        "instead of describing the mechanism the learner must apply.\n\n"
        f"6. `correction`: the card's Correction is not correct standard written {lang_name}. "
        "It still contains an error (a missing accent, a wrong ending or gender), adds a new error, "
        "or replaces the learner's word with a word of another meaning when they only misspelled the word they meant. "
        "Do not use this when the Correction is right but you would word it differently, "
        f"or when it leaves an article or adjective agreeing with a word that is not {lang_name} as the learner wrote it.\n\n"
        "Hypothesis markers ('?...?') are checked elsewhere: do not report on them.\n\n"
        "Allowed Pattern Taxonomy:\n"
        f"{taxonomy_prompt_block(language)}"
    )


def get_writing_task_system_prompt(language: Language = Language.DE) -> str:
    lang_name = LANGUAGE_NAMES[language]
    article_rule, requirement_guide = _LANGUAGE_TASK_EXAMPLES[language]
    return (
        f"You design short writing tasks for adult learners of {lang_name}. "
        "You are given the learner's CEFR level, a Text type, a Task length and the Target patterns the task must make them produce. "
        f"Write everything in English, except Word bank entries and single {lang_name} trigger words.\n\n"
        "1. scenario: 1-2 English sentences describing an everyday situation the learner could really be in, with one light twist "
        "(e.g. a flatmate ate your leftovers again, a parcel was delivered to the wrong neighbour, your train stopped in a field). "
        "The Text type fixes the form and the register: say who the learner writes to, so that the register follows from the reader. "
        "Size the situation to the requested number of words, and pitch the Text type to the CEFR level "
        "(at A1-A2 an opinion is what you like and why, a complaint is one problem and one request).\n"
        "   - Not absurd or fantastical: no spies, talking animals, aliens, ghosts or secret identities.\n"
        "   - No grammar instructions in the scenario; they belong in the requirements.\n"
        f"   - Every word the scenario forces the learner to use must be common {lang_name} at their CEFR level, or be in the word bank.\n"
        "2. requirements: exactly one per Target pattern, with that pattern's code. Each says in English what the learner must "
        "express, as something to say in the situation, so that the pattern is needed, "
        "worded like a content point in a Goethe or DELF writing task (e.g. 'Say why you can't come.'). "
        "The pattern's name is shown next to it, so use no grammar terms (not 'use a reflexive verb' or 'use the correct article').\n"
        f"   - It may name ONE {lang_name} trigger word in *asterisks*, and that word must really need the pattern. "
        f"Never say where anything goes in the sentence, and never give a {lang_name} phrase, an article with a noun, an inflected form or a sentence.\n"
        f"{requirement_guide}"
        f"3. word_bank: 4-6 {lang_name} words the scenario needs that a learner at this level might not know, each with its English meaning.\n"
        f"   - Dictionary form only: nouns always {article_rule}, verbs as infinitives. "
        "No plurals, conjugated, declined or participle forms.\n"
        "   - Never show a Target pattern's form: no reflexive pronoun (sich, se, s') when a reflexive pattern is a Target, "
        "and no preposition after a verb when a preposition or verb+infinitive pattern is a Target.\n"
        "   - Only single words (a compound noun is fine). No possessives (my, mon, mein) and no phrases.\n"
        "   - Leave out words every learner at this level knows (e.g. tea, coffee, morning, good, house).\n"
        "   - When a gender, article or adjective-ending pattern is a Target, the word bank shows the article, "
        "so it must hold no noun of the kind that requirement asks about: if it asks about drinks, no drink is in the word bank.\n\n"
        f"NEVER write {lang_name} sentences for the learner."
    )


SYSTEM_PROMPT = get_system_prompt(Language.DE)
CRITIC_SYSTEM_PROMPT = get_critic_system_prompt(Language.DE)
WRITING_TASK_SYSTEM_PROMPT = get_writing_task_system_prompt(Language.DE)


def build_generator_messages(
    draft: str,
    critiques: list[Critique] | None = None,
    previous_analysis: Analysis | None = None,
    cefr_level: CEFRLevel | None = None,
    language: Language = Language.DE,
) -> list[BaseMessage]:
    lang_name = LANGUAGE_NAMES[language]
    user_content = f"Language: {lang_name}\nDraft: {draft}"
    if cefr_level:
        user_content += f"\nLearner Target CEFR Level: {cefr_level}"

    if previous_analysis is not None and critiques:
        user_content += "\n\n" + _retry_instructions(previous_analysis, critiques)
    return [
        SystemMessage(content=get_system_prompt(language)),
        HumanMessage(content=user_content),
    ]


def _retry_instructions(previous: Analysis, critiques: list[Critique]) -> str:
    cards = previous.cards
    attempt = (
        "\n".join(
            f"Card {i} (Quote='{c.quote}' -> Correction='{c.correction}'): Pattern={c.pattern_code}, Explanation='{c.explanation}'"
            for i, c in enumerate(cards, start=1)
        )
        or "(no cards)"
    )
    confirmed = ", ".join(f"'{h}'" for h in previous.confirmed_hypotheses) or "(none)"
    text = (
        f"Your previous attempt produced:\n{attempt}\n"
        f"Confirmed hypotheses: {confirmed}\n\n"
    )

    criticised = {c.card for c in critiques if c.card is not None}
    keep = [i for i in range(1, len(cards) + 1) if i not in criticised]
    if keep:
        text += (
            "Keep these cards exactly as they are: "
            + ", ".join(f"Card {i}" for i in keep)
            + ".\n\n"
        )

    text += "Fix these problems, then return the complete analysis:\n"
    for i in sorted(criticised):
        if i > len(cards):
            continue
        text += f"Card {i} ('{cards[i - 1].quote}'):\n"
        text += "".join(f"  - {c.message}\n" for c in critiques if c.card == i)
    whole = [c for c in critiques if c.card is None or c.card > len(cards)]
    if whole:
        text += "Whole analysis:\n"
        text += "".join(f"  - {c.message}\n" for c in whole)
    return text.rstrip("\n")


def build_critic_messages(
    draft: str,
    analysis: Analysis,
    language: Language = Language.DE,
) -> list[BaseMessage]:
    cards_summary = (
        "\n".join(
            f"Card {i}: Quote='{c.quote}' -> Correction='{c.correction}' (Pattern={c.pattern_code})\n"
            f"  Explanation: {c.explanation}"
            for i, c in enumerate(analysis.cards, start=1)
        )
    ) or "(No error cards generated)"

    user_content = (
        f"Learner Draft: {draft}\n\n"
        f"Generated Error Cards:\n{cards_summary}\n\n"
        f"Evaluate the cards against the {len(CriticRule)} rules."
    )

    return [
        SystemMessage(content=get_critic_system_prompt(language)),
        HumanMessage(content=user_content),
    ]


def build_writing_task_messages(
    cefr_level: CEFRLevel,
    target_patterns: list[PatternCode],
    task_length: TaskLength,
    text_type: TextType,
    language: Language = Language.DE,
    critique: str | None = None,
) -> list[BaseMessage]:
    lang_name = LANGUAGE_NAMES[language]
    patterns_desc = "\n".join(
        f"- {code} ({TAXONOMY[code]['name']}): {TAXONOMY[code]['summary']}"
        for code in target_patterns
    )
    user_content = (
        f"Target Language: {lang_name}\n"
        f"Learner CEFR Level: {cefr_level}\n"
        f"Text Type: {TEXT_TYPE_NAMES[text_type]} ({TEXT_TYPE_BRIEFS[text_type]})\n"
        f"Task Length: {task_length} (the learner will write about {TASK_LENGTH_WORDS[task_length]} words)\n"
        f"Target Patterns (write one requirement for each, with its code):\n{patterns_desc}"
    )
    if critique:
        user_content += f"\n\nYour previous task was rejected. Write a new one that fixes this:\n{critique}"
    return [
        SystemMessage(content=get_writing_task_system_prompt(language)),
        HumanMessage(content=user_content),
    ]
