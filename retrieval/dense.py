from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter
from typing import Dict, List, Tuple
from .corpus_loader import ChunkRecord


def ngrams(tokens: List[str], n: int) -> set:
    return {tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)}


def tokenize(text: str) -> List[str]:
    return re.findall(r"\w+", unicodedata.normalize("NFC", text or "").lower())


class DenseSemanticRetriever:
    """Semantic similarity retriever using n-gram overlap & token embeddings."""

    def __init__(self, records: List[ChunkRecord] = None):
        self.records = records or []

    def set_records(self, records: List[ChunkRecord]):
        self.records = records

    def score_pair(self, query: str, rec: ChunkRecord) -> float:
        q_tokens = tokenize(query)
        full_text = " ".join(rec.hierarchy_path) + " " + rec.text
        doc_tokens = tokenize(full_text)

        if not q_tokens or not doc_tokens:
            return 0.0

        # 1. Unigram Recall & Precision
        q_set = set(q_tokens)
        doc_set = set(doc_tokens)
        overlap = len(q_set.intersection(doc_set))
        if overlap == 0:
            return 0.0

        jaccard = overlap / len(q_set.union(doc_set))
        recall = overlap / len(q_set)

        # 2. Bigram Semantic Match
        q_bi = ngrams(q_tokens, 2)
        doc_bi = ngrams(doc_tokens, 2)
        bi_match = len(q_bi.intersection(doc_bi)) / len(q_bi) if q_bi else 0.0

        return 0.5 * recall + 0.3 * bi_match + 0.2 * jaccard

    def retrieve(self, query: str, top_k: int = 10, candidate_pool: List[ChunkRecord] = None) -> List[Tuple[ChunkRecord, float]]:
        targets = candidate_pool if candidate_pool is not None else self.records
        scored = [(rec, self.score_pair(query, rec)) for rec in targets]
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]
