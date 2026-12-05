from enum import StrEnum
from typing import TypedDict

ANALYZER_VERSION = 10


class Language(StrEnum):
    DE = "de"
    FR = "fr"


LANGUAGE_NAMES: dict[Language, str] = {
    Language.DE: "German",
    Language.FR: "French",
}


class PatternCode(StrEnum):
    WO_V2 = "WO-V2"
    WO_SEP = "WO-SEP"
    WO_VF = "WO-VF"
    WO_KLAM = "WO-KLAM"
    WO_TMP = "WO-TMP"

    KAS_AKK = "KAS-AKK"
    KAS_DAT = "KAS-DAT"
    KAS_GEN = "KAS-GEN"
    KAS_PREP = "KAS-PREP"
    KAS_2WEG = "KAS-2WEG"

    ADJ_END = "ADJ-END"
    ART_GEN = "ART-GEN"
    N_PL = "N-PL"
    PRO_REL = "PRO-REL"
    PRO_KAS = "PRO-KAS"

    V_KONJ = "V-KONJ"
    V_TEMP = "V-TEMP"
    V_PART = "V-PART"
    V_K2 = "V-K2"
    V_REFL = "V-REFL"

    PREP_W = "PREP-W"
    ORTH = "ORTH"
    WORTW = "WORTW"
    SONST = "SONST"

    FR_GEN = "FR-GEN"
    FR_PL = "FR-PL"
    FR_ADJ = "FR-ADJ"
    FR_ART = "FR-ART"

    FR_CONJ = "FR-CONJ"
    FR_AUX = "FR-AUX"
    FR_PP = "FR-PP"
    FR_IMP = "FR-IMP"
    FR_SUBJ = "FR-SUBJ"
    FR_COND = "FR-COND"
    FR_REFL = "FR-REFL"

    FR_CLIT = "FR-CLIT"
    FR_NEG = "FR-NEG"
    FR_REL = "FR-REL"
    FR_PREP = "FR-PREP"
    FR_INF = "FR-INF"
    FR_CEST = "FR-CEST"

    FR_ORTH = "FR-ORTH"
    FR_LEX = "FR-LEX"
    FR_AUTRE = "FR-AUTRE"


WORD_CHOICE_CODE: dict[Language, PatternCode] = {
    Language.DE: PatternCode.WORTW,
    Language.FR: PatternCode.FR_LEX,
}

PLACEMENT_CODES: frozenset[PatternCode] = frozenset(
    {
        PatternCode.WO_V2,
        PatternCode.WO_VF,
        PatternCode.WO_KLAM,
        PatternCode.WO_TMP,
    }
)


DETERMINER_CODES: dict[PatternCode, str] = {
    PatternCode.ART_GEN: "an adjective ending that doesn't fit is `ADJ-END`",
    PatternCode.FR_GEN: "an adjective that doesn't agree with its noun is `FR-ADJ`",
    PatternCode.FR_ART: "a missing elision (*je aime*) is `FR-ORTH`",
}

_DE_DETERMINER_STEMS = [
    "kein",
    "mein",
    "dein",
    "sein",
    "ihr",
    "unser",
    "euer",
    "eur",
    "dies",
    "jen",
    "jed",
    "welch",
    "manch",
    "solch",
]

DETERMINERS: dict[Language, frozenset[str]] = {
    Language.DE: frozenset(
        {"der", "die", "das", "den", "dem", "des"}
        | {"ein", "eine", "einen", "einem", "einer", "eines"}
        | {
            stem + ending
            for stem in _DE_DETERMINER_STEMS
            for ending in ("", "e", "en", "em", "er", "es")
        }
    ),
    Language.FR: frozenset(
        [
            "le",
            "la",
            "l",
            "les",
            "un",
            "une",
            "des",
            "du",
            "de",
            "d",
            "au",
            "aux",
            "mon",
            "ma",
            "mes",
            "ton",
            "ta",
            "tes",
            "son",
            "sa",
            "ses",
            "notre",
            "nos",
            "votre",
            "vos",
            "leur",
            "leurs",
            "ce",
            "cet",
            "cette",
            "ces",
            "quel",
            "quelle",
            "quels",
            "quelles",
            "aucun",
            "aucune",
            "tout",
            "toute",
            "tous",
            "toutes",
        ]
    ),
}


class TaskLength(StrEnum):
    """About how many words the learner chose to write for a Writing Task (L33)."""

    SHORT = "short"
    MEDIUM = "medium"
    LONG = "long"


TASK_LENGTH_WORDS: dict[TaskLength, int] = {
    TaskLength.SHORT: 30,
    TaskLength.MEDIUM: 60,
    TaskLength.LONG: 120,
}


class TextType(StrEnum):
    """The communicative purpose and register of a Writing Task (L30)."""

    MESSAGE = "message"
    PERSONAL_EMAIL = "personal_email"
    FORMAL_EMAIL = "formal_email"
    STORY = "story"
    OPINION = "opinion"
    COMPLAINT = "complaint"


TEXT_TYPE_NAMES: dict[TextType, str] = {
    TextType.MESSAGE: "Message",
    TextType.PERSONAL_EMAIL: "Personal email",
    TextType.FORMAL_EMAIL: "Formal email",
    TextType.STORY: "Story",
    TextType.OPINION: "Opinion",
    TextType.COMPLAINT: "Complaint",
}

TEXT_TYPE_BRIEFS: dict[TextType, str] = {
    TextType.MESSAGE: "informal; a chat or text message to a friend, flatmate or family member, "
    "e.g. to arrange, change or ask about something",
    TextType.PERSONAL_EMAIL: "informal; an email to a friend or relative, e.g. to share news, "
    "invite, thank or apologise",
    TextType.FORMAL_EMAIL: "formal, polite address; an email to someone the learner doesn't know well "
    "(a landlord, a teacher, an office, a company), e.g. to ask for information, "
    "cancel or move an appointment, or apologise",
    TextType.STORY: "informal; telling a friend about something that happened "
    "(a trip, a weekend, a small mishap), mostly in the past",
    TextType.OPINION: "neutral; a post in an online forum or comment section giving the learner's "
    "opinion on an everyday question, with reasons",
    TextType.COMPLAINT: "formal, polite address; a complaint to a business, a landlord or an office "
    "about a problem, asking for a solution",
}


class CEFRLevel(StrEnum):
    A1 = "A1"
    A2 = "A2"
    B1 = "B1"
    B2 = "B2"


CEFR_RANK: dict[CEFRLevel, int] = {
    CEFRLevel.A1: 1,
    CEFRLevel.A2: 2,
    CEFRLevel.B1: 3,
    CEFRLevel.B2: 4,
}


class PatternMetadata(TypedDict):
    language: Language
    name: str
    group: str
    stage: int | None
    cefr: CEFRLevel
    treatable: bool
    summary: str


TAXONOMY: dict[PatternCode, PatternMetadata] = {
    PatternCode.WO_V2: {
        "language": Language.DE,
        "name": "Verb-second in main clauses",
        "group": "Word order",
        "stage": 4,
        "cefr": CEFRLevel.A1,
        "treatable": True,
        "summary": 'finite verb must be second constituent ("Gestern habe ich…")',
    },
    PatternCode.WO_SEP: {
        "language": Language.DE,
        "name": "Separable-verb split",
        "group": "Word order",
        "stage": 3,
        "cefr": CEFRLevel.A1,
        "treatable": True,
        "summary": 'separable prefix moves to clause end ("Ich rufe dich morgen an")',
    },
    PatternCode.WO_VF: {
        "language": Language.DE,
        "name": "Verb-final in subordinate clauses",
        "group": "Word order",
        "stage": 5,
        "cefr": CEFRLevel.A2,
        "treatable": True,
        "summary": "finite verb at end after weil/dass/wenn/ob/relative clauses",
    },
    PatternCode.WO_KLAM: {
        "language": Language.DE,
        "name": "Verbal bracket (Satzklammer)",
        "group": "Word order",
        "stage": 3,
        "cefr": CEFRLevel.A1,
        "treatable": True,
        "summary": "participle/infinitive at clause end with haben/sein/werden/modals",
    },
    PatternCode.WO_TMP: {
        "language": Language.DE,
        "name": "Time–manner–place ordering",
        "group": "Word order",
        "stage": None,
        "cefr": CEFRLevel.B1,
        "treatable": True,
        "summary": "adverbial ordering: temporal before manner before place",
    },
    PatternCode.KAS_AKK: {
        "language": Language.DE,
        "name": "Accusative for direct objects",
        "group": "Case",
        "stage": None,
        "cefr": CEFRLevel.A1,
        "treatable": True,
        "summary": 'direct object takes accusative ("Ich sehe den Mann")',
    },
    PatternCode.KAS_DAT: {
        "language": Language.DE,
        "name": "Dative objects & dative verbs",
        "group": "Case",
        "stage": None,
        "cefr": CEFRLevel.A2,
        "treatable": True,
        "summary": "indirect objects and verbs like helfen/danken/gefallen take dative",
    },
    PatternCode.KAS_GEN: {
        "language": Language.DE,
        "name": "Genitive",
        "group": "Case",
        "stage": None,
        "cefr": CEFRLevel.B2,
        "treatable": True,
        "summary": "possession and genitive prepositions (wegen, trotz, während)",
    },
    PatternCode.KAS_PREP: {
        "language": Language.DE,
        "name": "Case after fixed-case prepositions",
        "group": "Case",
        "stage": None,
        "cefr": CEFRLevel.A2,
        "treatable": True,
        "summary": "mit/aus/bei/nach/von/zu → dative; für/ohne/gegen/durch/um → accusative",
    },
    PatternCode.KAS_2WEG: {
        "language": Language.DE,
        "name": "Two-way prepositions",
        "group": "Case",
        "stage": None,
        "cefr": CEFRLevel.A2,
        "treatable": True,
        "summary": "an/auf/in/über/unter: accusative for motion, dative for location",
    },
    PatternCode.ADJ_END: {
        "language": Language.DE,
        "name": "Adjective endings",
        "group": "Agreement",
        "stage": None,
        "cefr": CEFRLevel.B1,
        "treatable": True,
        "summary": "declension after der-words, ein-words, and bare nouns",
    },
    PatternCode.ART_GEN: {
        "language": Language.DE,
        "name": "Article–gender agreement",
        "group": "Agreement",
        "stage": None,
        "cefr": CEFRLevel.A1,
        "treatable": True,
        "summary": "article/determiner must match noun's grammatical gender",
    },
    PatternCode.N_PL: {
        "language": Language.DE,
        "name": "Plural formation",
        "group": "Agreement",
        "stage": None,
        "cefr": CEFRLevel.A1,
        "treatable": True,
        "summary": "wrong or missing plural form",
    },
    PatternCode.PRO_REL: {
        "language": Language.DE,
        "name": "Relative pronouns",
        "group": "Agreement",
        "stage": 5,
        "cefr": CEFRLevel.B1,
        "treatable": True,
        "summary": "relative pronoun agrees in gender/number with antecedent, case from clause",
    },
    PatternCode.PRO_KAS: {
        "language": Language.DE,
        "name": "Personal-pronoun case/reference",
        "group": "Agreement",
        "stage": None,
        "cefr": CEFRLevel.A2,
        "treatable": True,
        "summary": "mir/mich, ihm/ihn confusion; unclear pronoun reference",
    },
    PatternCode.V_KONJ: {
        "language": Language.DE,
        "name": "Subject–verb agreement / conjugation",
        "group": "Verbs",
        "stage": None,
        "cefr": CEFRLevel.A1,
        "treatable": True,
        "summary": "person/number endings, irregular present-tense stems (du fährst)",
    },
    PatternCode.V_TEMP: {
        "language": Language.DE,
        "name": "Tense choice & formation",
        "group": "Verbs",
        "stage": None,
        "cefr": CEFRLevel.A2,
        "treatable": True,
        "summary": "Perfekt vs. Präteritum, haben vs. sein auxiliary, future with werden",
    },
    PatternCode.V_PART: {
        "language": Language.DE,
        "name": "Participle formation",
        "group": "Verbs",
        "stage": None,
        "cefr": CEFRLevel.A2,
        "treatable": True,
        "summary": "ge- placement, strong vs. weak participles (gegangen, gearbeitet)",
    },
    PatternCode.V_K2: {
        "language": Language.DE,
        "name": "Konjunktiv II",
        "group": "Verbs",
        "stage": None,
        "cefr": CEFRLevel.B1,
        "treatable": True,
        "summary": "hypotheticals and polite forms: würde + inf, hätte/wäre/könnte",
    },
    PatternCode.V_REFL: {
        "language": Language.DE,
        "name": "Reflexive verbs",
        "group": "Verbs",
        "stage": None,
        "cefr": CEFRLevel.A2,
        "treatable": True,
        "summary": "missing/wrong reflexive pronoun (sich freuen auf)",
    },
    PatternCode.PREP_W: {
        "language": Language.DE,
        "name": "Preposition choice",
        "group": "Other",
        "stage": None,
        "cefr": CEFRLevel.B1,
        "treatable": True,
        "summary": "wrong preposition for verb/noun (warten auf, Angst vor)",
    },
    PatternCode.ORTH: {
        "language": Language.DE,
        "name": "Spelling & capitalization",
        "group": "Other",
        "stage": None,
        "cefr": CEFRLevel.A1,
        "treatable": True,
        "summary": "noun capitalization, umlauts, ß/ss",
    },
    PatternCode.WORTW: {
        "language": Language.DE,
        "name": "Word choice / idiomaticity",
        "group": "Other",
        "stage": None,
        "cefr": CEFRLevel.B2,
        "treatable": False,
        "summary": "a word that is not German (a Vocabulary gap), or grammatical but unidiomatic phrasing",
    },
    PatternCode.SONST: {
        "language": Language.DE,
        "name": "Other",
        "group": "Other",
        "stage": None,
        "cefr": CEFRLevel.B2,
        "treatable": False,
        "summary": "anything not covered by another code",
    },
    PatternCode.FR_GEN: {
        "language": Language.FR,
        "name": "Noun gender & determiner agreement",
        "group": "Agreement",
        "stage": None,
        "cefr": CEFRLevel.A1,
        "treatable": True,
        "summary": "determiner (le/la, un/une, mon/ma, ce/cet/cette) must match noun gender",
    },
    PatternCode.FR_PL: {
        "language": Language.FR,
        "name": "Written plural & number agreement",
        "group": "Agreement",
        "stage": None,
        "cefr": CEFRLevel.A1,
        "treatable": True,
        "summary": "silent plural -s/-x on nouns (-al → -aux, -eau → -eaux) and number match between determiner and noun",
    },
    PatternCode.FR_ADJ: {
        "language": Language.FR,
        "name": "Adjective agreement & placement",
        "group": "Agreement",
        "stage": None,
        "cefr": CEFRLevel.A1,
        "treatable": True,
        "summary": "gender/number agreement on adjectives and pre- vs post-nominal placement (BAGS)",
    },
    PatternCode.FR_ART: {
        "language": Language.FR,
        "name": "Article & partitive selection",
        "group": "Agreement",
        "stage": None,
        "cefr": CEFRLevel.A2,
        "treatable": True,
        "summary": "partitive (du/de la/des) vs definite (le/la/les) vs reduction to 'de' after negation or quantity",
    },
    PatternCode.FR_CONJ: {
        "language": Language.FR,
        "name": "Subject–verb conjugation",
        "group": "Verbs",
        "stage": None,
        "cefr": CEFRLevel.A1,
        "treatable": True,
        "summary": "person/number verb endings and irregular stems in present/future",
    },
    PatternCode.FR_AUX: {
        "language": Language.FR,
        "name": "Auxiliary selection (être vs avoir)",
        "group": "Verbs",
        "stage": None,
        "cefr": CEFRLevel.A2,
        "treatable": True,
        "summary": "DR & MRS VANDERTRAMP motion/state verbs and all reflexive verbs require être in compound tenses",
    },
    PatternCode.FR_PP: {
        "language": Language.FR,
        "name": "Past participle formation & agreement",
        "group": "Verbs",
        "stage": None,
        "cefr": CEFRLevel.B1,
        "treatable": True,
        "summary": "participle form (-é/-i/-u/irregular) and agreement with subject (être) or preceding COD (avoir)",
    },
    PatternCode.FR_IMP: {
        "language": Language.FR,
        "name": "Passé composé vs Imparfait aspect",
        "group": "Verbs",
        "stage": None,
        "cefr": CEFRLevel.A2,
        "treatable": True,
        "summary": "completed foreground event (passé composé) vs ongoing background/habitual state (imparfait)",
    },
    PatternCode.FR_SUBJ: {
        "language": Language.FR,
        "name": "Subjonctif mood",
        "group": "Verbs",
        "stage": None,
        "cefr": CEFRLevel.B1,
        "treatable": True,
        "summary": "subjunctive required after necessity, emotion, doubt, or conjunctions like bien que / pour que",
    },
    PatternCode.FR_COND: {
        "language": Language.FR,
        "name": "Conditionnel & si-clause tense sequence",
        "group": "Verbs",
        "stage": None,
        "cefr": CEFRLevel.B1,
        "treatable": True,
        "summary": "si + imparfait → conditionnel présent; never put conditionnel or futur directly after 'si'",
    },
    PatternCode.FR_REFL: {
        "language": Language.FR,
        "name": "Pronominal & reflexive verbs",
        "group": "Verbs",
        "stage": None,
        "cefr": CEFRLevel.A2,
        "treatable": True,
        "summary": "missing or mismatched reflexive pronoun (me/te/se/nous/vous) in pronominal verbs",
    },
    PatternCode.FR_CLIT: {
        "language": Language.FR,
        "name": "Clitic object pronouns & ordering",
        "group": "Syntax",
        "stage": 4,
        "cefr": CEFRLevel.B1,
        "treatable": True,
        "summary": "direct (le/la/les) vs indirect (lui/leur) vs adverbial (y/en) choice and pre-verbal placement",
    },
    PatternCode.FR_NEG: {
        "language": Language.FR,
        "name": "Negation structure & placement",
        "group": "Syntax",
        "stage": 3,
        "cefr": CEFRLevel.A1,
        "treatable": True,
        "summary": "two-part negation (ne ... pas/jamais/rien/plus) brackets the finite verb or auxiliary",
    },
    PatternCode.FR_REL: {
        "language": Language.FR,
        "name": "Relative pronouns (qui/que/dont/où)",
        "group": "Syntax",
        "stage": 5,
        "cefr": CEFRLevel.B1,
        "treatable": True,
        "summary": "qui (subject), que (direct object), dont (de-complement), où (place/time)",
    },
    PatternCode.FR_PREP: {
        "language": Language.FR,
        "name": "Prepositions & mandatory contractions",
        "group": "Syntax",
        "stage": None,
        "cefr": CEFRLevel.A1,
        "treatable": True,
        "summary": "mandatory contractions (à+le→au, à+les→aux, de+le→du, de+les→des) and place prepositions (à/en/dans/chez)",
    },
    PatternCode.FR_INF: {
        "language": Language.FR,
        "name": "Verb + infinitive government (à / de / Ø)",
        "group": "Syntax",
        "stage": None,
        "cefr": CEFRLevel.B1,
        "treatable": True,
        "summary": "correct linking preposition before an infinitive (décider de, réussir à, vouloir + Ø)",
    },
    PatternCode.FR_CEST: {
        "language": Language.FR,
        "name": "c'est vs il/elle est",
        "group": "Syntax",
        "stage": None,
        "cefr": CEFRLevel.A2,
        "treatable": True,
        "summary": "c'est before a determiner + noun, a stressed pronoun, or an adjective about a situation or idea (c'est génial); il/elle est before a bare profession or nationality, or an adjective describing a specific person or thing",
    },
    PatternCode.FR_ORTH: {
        "language": Language.FR,
        "name": "Spelling, accents & elision",
        "group": "Other",
        "stage": None,
        "cefr": CEFRLevel.A1,
        "treatable": True,
        "summary": "misspelled or missing letters, accents (é/è/ê/ç), mandatory elision before vowel/mute h (j'/l'/qu'/n'), a vs à",
    },
    PatternCode.FR_LEX: {
        "language": Language.FR,
        "name": "Word choice / idiomaticity",
        "group": "Other",
        "stage": None,
        "cefr": CEFRLevel.B2,
        "treatable": False,
        "summary": "a word that is not French (a Vocabulary gap), or grammatical but unidiomatic phrasing",
    },
    PatternCode.FR_AUTRE: {
        "language": Language.FR,
        "name": "Other French morphosyntax",
        "group": "Other",
        "stage": None,
        "cefr": CEFRLevel.B2,
        "treatable": False,
        "summary": "French grammar issue not covered by another specific code",
    },
}


def taxonomy_prompt_block(language: Language = Language.DE) -> str:
    """Formats the taxonomy list for the given language for inclusion in prompts."""
    return "\n".join(
        f"- {code.value} ({meta['name']}): {meta['summary']}"
        for code, meta in TAXONOMY.items()
        if meta["language"] == language
    )
