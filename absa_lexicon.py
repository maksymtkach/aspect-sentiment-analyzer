import spacy
import pandas as pd
from spacy.tokens.doc import Doc

nlp = spacy.load("en_core_web_sm")

def print_tokens(doc: Doc, incl_pos=False):
    indexes = []
    texts = []
    is_alphas = []
    is_puncts = []
    pos_tags = []
    syntatic_deps = []
    syntatic_heads = []
    nums = []
    for token in doc:
        indexes.append(token.i)
        texts.append(token.text)
        is_alphas.append(token.is_alpha)
        is_puncts.append(token.is_punct)
        nums.append(token.like_num)
        pos_tags.append(token.pos_)
        syntatic_deps.append(token.dep_)
        syntatic_heads.append(token.head.text)

    df = pd.DataFrame({"Texts": texts, "Alpha": is_alphas, "Punct": is_puncts, "Nums": nums, "POS tag": pos_tags, "Syntactic Dep": syntatic_deps, "Syntactic Head": syntatic_heads})
    return df.T

def find_pairs(text):
    pass

TESTS = ["The view was stunning.", "The pizza was great.",  "The hotel room was spacious and the view was stunning."]

if __name__ == "__main__":
    for test in TESTS:
        print(print_tokens(nlp(test)))
