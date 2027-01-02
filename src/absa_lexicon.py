"""
absa_lexicon.py

Your core ABSA implementation. This is the module api.py imports from.
Everything below is scaffolding -- the actual aspect/opinion linking,
negation handling, and intensifier scaling are your job (see the
assignment, sections 3-5).

Do not put FastAPI code in this file -- keep the API layer in api.py.
"""

from dataclasses import dataclass

from spacy.lang.lex_attrs import lower
from spacy.tokens import Token
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

import spacy

nlp = spacy.load("en_core_web_sm")

lexicon = SentimentIntensityAnalyzer().lexicon

CUSTOM = {"spacious": 2, "unhelpful": -2, "forgettable": -2, "okay": 0} # in VADER scale (-4, 4)

TESTS = ["The view was stunning.", "The pizza was great.",  "The hotel room was spacious but the view was not so stunning.", "Customer support was unhelpful and rude."]


# TODO: bring in NEGATION_WORDS / INTENSIFIERS from the exploration notebook
# (copy them here as constants, or factor them into a shared module)

def find_child(token, dep_names: set[str]) -> Token | None:
    for c in token.children:
        if c.dep_ in dep_names:
            return c

    return None

def has_children(token: Token, more_than: int =0) -> bool:
    return sum(1 for x in token.children) > more_than

def score_word(opinion):
    word = lower(opinion)
    score = CUSTOM.get(word, lexicon.get(word))
    if score is None:
        return score
    return score / 4

@dataclass
class AspectSentiment:
    aspect: str
    aspect_span: tuple[int, int]      # MANDATORY -- (start_char, end_char)
    sentiment: str                     # "positive" | "negative" | "neutral"
    sentiment_degree: float             # in [-1.0, 1.0]
    evidence: str
    evidence_span: tuple[int, int]       # MANDATORY -- (start_char, end_char)

def make_record(aspect, opinion, is_negated):
    score = score_word(opinion.text)
    if score is None:
        return None
    if is_negated:
        score = score * -0.74
    score = max(-1.0, min(1.0, score))

    if score > 0.1:
        label = 'positive'
    elif score < -0.1:
        label = 'negative'
    else:
        label = 'neutral'

    return AspectSentiment(
        aspect=aspect.text,
        aspect_span=(aspect.start_char, aspect.end_char),
        sentiment=label,
        sentiment_degree=score,
        evidence=opinion.text,
        evidence_span=(opinion.idx, opinion.idx + len(opinion)),
    )

def analyze(text: str) -> list[AspectSentiment]:
    """
    Extract aspect-sentiment pairs from `text`.

    Returns a list of AspectSentiment records. See the assignment
    (section 6) for exactly what each field means and how
    sentiment_degree should be computed.
    """
    doc = nlp(text)
    results: list[AspectSentiment] = []
    for token in doc:
        if has_children(token, more_than=1):
            nom_subject_token: Token | None = find_child(token, {'nsubj'}) # life
            adj_complement_token: Token | None = find_child(token, {'acomp'}) # amazing

            if not (nom_subject_token and adj_complement_token):
                continue

            if nom_subject_token.pos_ == 'PRON': # it
                continue

            negation = find_child(token, {'neg'})
            is_negated = True if negation else False

            compound: Token | None = (
                find_child(nom_subject_token, {'compound'}) if nom_subject_token else None
            ) # battery
            start = compound.i if compound else nom_subject_token.i
            aspect = doc[start: nom_subject_token.i + 1]

            # first opinion
            record = make_record(aspect, adj_complement_token, is_negated)
            if record:
                results.append(record)

            # second opinion
            second = find_child(adj_complement_token, {'conj'}) # {is, ...}
            if second:
                cc = find_child(adj_complement_token, {'cc'}) # coordinating conjunction
                has_but = cc is not None and lower(cc.text) == 'but' # but
                has_own_not = find_child(second, {'neg'}) is not None # but not ...
                second_negated = has_own_not or (is_negated and not has_but) # but not ... / and not ...
                record = make_record(aspect, second, second_negated)
                if record:
                    results.append(record)

    return results

    # TODO 1: find aspect candidates
    #   e.g. doc.noun_chunks, or nouns with dep_ in {"nsubj", "dobj", "attr"}

    # TODO 2: for each aspect, walk the dependency tree to find the linked
    #   opinion word(s) -- amod, acomp (via copula), conj, etc.

    # TODO 3: look up a base sentiment score for the opinion word/phrase in
    #   your lexicon (+ CUSTOM_LEXICON if you're using one)

    # TODO 4: check for negation in the opinion word's subtree/neighbourhood
    #   (token.dep_ == "neg", or NEGATION_WORDS within a small window) and
    #   flip the sign of the score if found

    # TODO 5: check for intensifiers/downtoners near the opinion word and
    #   scale the score accordingly

    # TODO 6: normalize the final score into [-1.0, 1.0] -> sentiment_degree,
    #   and derive the discrete sentiment label from its sign/magnitude
    #   (small neutral band around zero, e.g. -0.1 <= degree <= 0.1)

    # TODO 7: build and append an AspectSentiment record, using
    #   chunk.start_char / chunk.end_char (or token.idx) for the spans --
    #   don't compute offsets by string-searching

if __name__ == "__main__":
    # Quick manual sanity check while you build -- not a substitute for the
    # real evaluation, which happens through the API in api.py.
    sample = "The battery life is amazing but the screen is not great."
    for result in analyze(sample):
        print(result)