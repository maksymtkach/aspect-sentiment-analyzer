from typing import TypedDict

from typing import TypedDict

import pandas as pd
import spacy
from spacy.lang.lex_attrs import lower
from spacy.tokens import Token
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

nlp = spacy.load("en_core_web_sm")

LEXICON = SentimentIntensityAnalyzer().lexicon

CUSTOM = {"spacious": 2, "unhelpful": -2}

class Pair(TypedDict):
    aspect: str
    is_negated: bool
    opinion: str

def has_children(token: Token, more_than: int =0) -> bool:
    return sum(1 for x in token.children) > more_than

def find_child(token, dep_name) -> Token | None:
    if dep_name not in nlp.get_pipe("parser").labels:
        raise ValueError(f"{dep_name} is not in the list of possible token deps")

    for c in token.children:
        if c.dep_ == dep_name:
            return c

    return None

def find_pairs(doc) -> list[Pair]:
    pairs: list[Pair] = []
    for token in doc:
        if has_children(token, more_than=1):
            nom_subject_token: Token | None = find_child(token, 'nsubj')
            adj_complement_token: Token | None = find_child(token, 'acomp')

            if not (nom_subject_token and adj_complement_token):
                continue

            negation = find_child(token, 'neg')
            is_negated = True if negation else False

            compound: Token | None = find_child(nom_subject_token, 'compound') if nom_subject_token else None
            start = compound.i if compound else nom_subject_token.i
            aspect = str(doc[start : nom_subject_token.i + 1])

            cc = find_child(adj_complement_token, 'cc') if adj_complement_token else None
            if adj_complement_token and cc:
                conjunction = find_child(adj_complement_token, 'conj')
                opinion = conjunction.text if conjunction else ''
                pairs.append({'aspect': aspect, 'opinion': opinion, 'is_negated': is_negated})

            opinion = adj_complement_token.text if adj_complement_token else ''
            pairs.append({'aspect': aspect, 'opinion': opinion, 'is_negated': is_negated})

    return pairs

def score_word(opinion, is_negated):
    word = lower(opinion)
    score = LEXICON.get(word) or CUSTOM.get(word)
    if score is None:
        return score
    return (score / 4) * (-0.74 if is_negated else 1)

def analyze(text, verbose=True):
    doc = nlp(text)
    pairs = find_pairs(doc)

    for p in pairs:
        score = score_word(p['opinion'], p['is_negated'])
        if score is None:
            status = "None"
        elif score < -0.1:
            status = 'negative'
        elif score > 0.1:
            status = 'positive'
        else:
            status = 'neutral'

        if verbose:
            status = f"{status} ({score})"
        print((p['aspect'], p['opinion']), '->', status)

TESTS = ["The view was stunning.", "The pizza was great.",  "The hotel room was spacious but the view was not so stunning.", "Customer support was unhelpful and rude."]
if __name__ == "__main__":
    for test in TESTS:
        analyze(test)
