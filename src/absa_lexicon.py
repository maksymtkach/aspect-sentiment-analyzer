"""
absa_lexicon.py

Your core ABSA implementation. This is the module api.py imports from.
Everything below is scaffolding -- the actual aspect/opinion linking,
negation handling, and intensifier scaling are your job (see the
assignment, sections 3-5).

Do not put FastAPI code in this file -- keep the API layer in api.py.
"""

from dataclasses import dataclass
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

import spacy

nlp = spacy.load("en_core_web_sm")

lexicon = SentimentIntensityAnalyzer().lexicon

# TODO: bring in NEGATION_WORDS / INTENSIFIERS from the exploration notebook
# (copy them here as constants, or factor them into a shared module)


@dataclass
class AspectSentiment:
    aspect: str
    aspect_span: tuple[int, int]      # MANDATORY -- (start_char, end_char)
    sentiment: str                     # "positive" | "negative" | "neutral"
    sentiment_degree: float             # in [-1.0, 1.0]
    evidence: str
    evidence_span: tuple[int, int]       # MANDATORY -- (start_char, end_char)


def analyze(text: str) -> list[AspectSentiment]:
    """
    Extract aspect-sentiment pairs from `text`.

    Returns a list of AspectSentiment records. See the assignment
    (section 6) for exactly what each field means and how
    sentiment_degree should be computed.
    """
    doc = nlp(text)
    results: list[AspectSentiment] = []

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

    return results


if __name__ == "__main__":
    # Quick manual sanity check while you build -- not a substitute for the
    # real evaluation, which happens through the API in api.py.
    sample = "The battery life is amazing but the screen is not great."
    for result in analyze(sample):
        print(result)