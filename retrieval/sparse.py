from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter, defaultdict
from typing import Dict, List, Tuple, Any
from .corpus_loader import ChunkRecord


def tokenize_vn(text: str) -> List[str]:
    text = unicodedata.normalize("NFC", text or "").lower()
    return re.findall(r"\w+", text)


class BM25Retriever:
    """High-performance Inverted-Index BM25 retriever for Vietnamese text."""

    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.corpus_size = 0
        self.avg_dl = 0.0
        self.doc_lens: List[int] = []
        self.inverted_index: Dict[str, List[Tuple[int, int]]] = defaultdict(list)
        self.idf: Dict[str, float] = {}
        self.records: List[ChunkRecord] = []

    def fit(self, records: List[ChunkRecord]):
        self.records = records
        self.corpus_size = len(records)
        total_len = 0
        self.doc_lens = [0] * self.corpus_size
        self.inverted_index = defaultdict(list)
        doc_freqs = Counter()

        for i, rec in enumerate(records):
            full_text = " ".join(rec.hierarchy_path) + " " + rec.text
            tokens = tokenize_vn(full_text)
            dl = len(tokens)
            self.doc_lens[i] = dl
            total_len += dl
            tf = Counter(tokens)
            for t, cnt in tf.items():
                self.inverted_index[t].append((i, cnt))
                doc_freqs[t] += 1

        self.avg_dl = total_len / self.corpus_size if self.corpus_size > 0 else 1.0

        for term, df in doc_freqs.items():
            self.idf[term] = math.log(1.0 + (self.corpus_size - df + 0.5) / (df + 0.5))

    def retrieve(
        self,
        query: str,
        top_k: int = 10,
        candidate_pool: List[ChunkRecord] = None,
    ) -> List[Tuple[ChunkRecord, float]]:
        q_tokens = tokenize_vn(query)
        if not q_tokens:
            return []

        # When searching in candidate pool (benchmark mode)
        if candidate_pool is not None:
            scores = []
            for rec in candidate_pool:
                full_text = " ".join(rec.hierarchy_path) + " " + rec.text
                tokens = tokenize_vn(full_text)
                tf = Counter(tokens)
                dl = len(tokens)

                score = 0.0
                for t in q_tokens:
                    if t in tf:
                        freq = tf[t]
                        idf = self.idf.get(t, 1.0)
                        numerator = freq * (self.k1 + 1.0)
                        denominator = freq + self.k1 * (1.0 - self.b + self.b * (dl / (self.avg_dl or 1.0)))
                        score += idf * (numerator / denominator)
                scores.append((rec, score))

            scores.sort(key=lambda x: x[1], reverse=True)
            return scores[:top_k]

        # Fast inverted index retrieval across entire corpus
        doc_scores = defaultdict(float)
        for t in q_tokens:
            if t not in self.inverted_index:
                continue
            idf = self.idf.get(t, 0.5)
            for doc_idx, freq in self.inverted_index[t]:
                dl = self.doc_lens[doc_idx]
                numerator = freq * (self.k1 + 1.0)
                denominator = freq + self.k1 * (1.0 - self.b + self.b * (dl / self.avg_dl))
                doc_scores[doc_idx] += idf * (numerator / denominator)

        top_docs = sorted(doc_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        return [(self.records[idx], sc) for idx, sc in top_docs]
