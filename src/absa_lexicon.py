"""
Core ABSA implementation. This is the module api.py imports from.
"""
import spacy
from spacy.tokens import Token
from dataclasses import dataclass
from spacy.lang.lex_attrs import lower
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

nlp = spacy.load("en_core_web_sm")

lexicon = SentimentIntensityAnalyzer().lexicon

CUSTOM = {
    "spacious": 2,
    "unhelpful": -2,
    "forgettable": -2,
    "okay": 0
} # VADER scale (-4, 4)



# TODO: bring in NEGATION_WORDS / INTENSIFIERS from the exploration notebook
# (copy them here as constants, or factor them into a shared module)

def find_child(token, dep_names: set[str]) -> Token | None:
    """Find the first child of the given token that has matching dep from the `dep_names` set"""
    for c in token.children:
        if c.dep_ in dep_names:
            return c

    return None

def has_children(token: Token, more_than: int =0) -> bool:
    """Return True if the given token has > `more_than` children, otherwise False"""
    return sum(1 for x in token.children) > more_than

def score_word(opinion):
    """Score a word by custom dict and VADER lexicon dict"""
    word = lower(opinion)
    score = CUSTOM.get(word, lexicon.get(word)) # some of VADERs scores are not representative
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

def get_aspect(doc, noun):
    """Give the span of `compound` token among children of the given token"""
    compound = find_child(noun, {'compound'})
    start = compound.i if compound else noun.i
    return doc[start : noun.i + 1]

def analyze(text: str) -> list[AspectSentiment]:
    """
    Extract aspect-sentiment pairs from `text`.
    Returns a list of AspectSentiment records.
    """
    doc = nlp(text)
    results: list[AspectSentiment] = []
    for token in doc:
        # "loved the design"
        obj = find_child(token, {'dobj'}) # design
        if token.pos_ == 'VERB' and obj and obj.pos_ != 'PRON':
            is_negated = find_child(token, {'neg'}) is not None
            record = make_record(get_aspect(doc, obj), token, is_negated)
            if record:
                results.append(record)
        if has_children(token, more_than=1):
            nom_subject_token: Token | None = find_child(token, {'nsubj'}) # life
            adj_complement_token: Token | None = find_child(token, {'acomp'}) # amazing

            if not (nom_subject_token and adj_complement_token):
                continue

            if nom_subject_token.pos_ == 'PRON': # it
                continue

            negation = find_child(token, {'neg'})
            is_negated = True if negation else False

            aspect = get_aspect(doc, nom_subject_token)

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

    # TODO 5: check for intensifiers/downtoners near the opinion word and
    #   scale the score accordingly

    # TODO 6: normalize the final score into [-1.0, 1.0] -> sentiment_degree,
    #   and derive the discrete sentiment label from its sign/magnitude
    #   (small neutral band around zero, e.g. -0.1 <= degree <= 0.1)


if __name__ == "__main__":
    SMOKE_TESTS = [
        "The view was stunning.",
        "The pizza was great.",
        "The hotel room was spacious but the view was not so stunning.",
        "Customer support was unhelpful and rude."
    ]
    for test in SMOKE_TESTS:
        for result in analyze(test):
            print(result)