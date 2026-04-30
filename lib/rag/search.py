import json
import os
import math
import re
from collections import Counter

KNOWLEDGE_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "knowledge")


def load_knowledge_base():
    docs = []
    for filename in os.listdir(KNOWLEDGE_DIR):
        if filename.endswith(".json"):
            with open(os.path.join(KNOWLEDGE_DIR, filename)) as f:
                docs.extend(json.load(f))
    return docs


def tokenize(text):
    return re.findall(r'\w+', text.lower())


class BM25Index:
    def __init__(self, documents):
        self.documents = documents
        self.doc_texts = []
        self.doc_tokens = []
        self.df = Counter()
        self.avgdl = 0
        self._build(documents)

    def _build(self, documents):
        for doc in documents:
            text = f"{doc['pattern_name']} {doc['description']} {' '.join(doc['detection_signals'])}"
            tokens = tokenize(text)
            self.doc_texts.append(text)
            self.doc_tokens.append(tokens)
            for t in set(tokens):
                self.df[t] += 1
        total = sum(len(t) for t in self.doc_tokens)
        self.avgdl = total / len(self.doc_tokens) if self.doc_tokens else 1

    def search(self, query, top_k=3):
        query_tokens = tokenize(query)
        n = len(self.documents)
        scores = []
        k1, b = 1.5, 0.75
        for i, doc_tokens in enumerate(self.doc_tokens):
            score = 0
            dl = len(doc_tokens)
            tf_map = Counter(doc_tokens)
            for qt in query_tokens:
                if qt not in self.df:
                    continue
                tf = tf_map.get(qt, 0)
                idf = math.log((n - self.df[qt] + 0.5) / (self.df[qt] + 0.5) + 1)
                numerator = tf * (k1 + 1)
                denominator = tf + k1 * (1 - b + b * dl / self.avgdl)
                score += idf * numerator / denominator
            scores.append((score, i))
        scores.sort(reverse=True)
        return [self.documents[i] for _, i in scores[:top_k]]


_index = None


def get_index():
    global _index
    if _index is None:
        docs = load_knowledge_base()
        _index = BM25Index(docs)
    return _index


def search_patterns(code_text, top_k=3):
    index = get_index()
    return index.search(code_text, top_k=top_k)
