import math
import re
from collections import Counter, defaultdict
import numpy as np


def tokenize(text):
    if not text:
        return []
    words = re.findall(r"\w+", text.lower())
    bigrams = [f"{words[i]}_{words[i + 1]}" for i in range(len(words) - 1)]
    return words + bigrams


def format_chunk_text(chunk_meta, chunk_texts):
    cid = chunk_meta["chunk_id"]
    t_obj = chunk_texts.get(cid, {})
    title = chunk_meta.get("document_title", "")
    ident = chunk_meta.get("doc_identity", "")
    art = chunk_meta.get("article")
    cl = chunk_meta.get("clause")
    pt = chunk_meta.get("point")
    h_path = " ".join(t_obj.get("hierarchy_path", [])[1:])
    body = t_obj.get("text", "")
    loc_parts = []
    if art is not None:
        loc_parts.append(f"Điều {art}")
    if cl is not None:
        loc_parts.append(f"khoản {cl}")
    if pt:
        loc_parts.append(f"điểm {pt}")
    loc = " ".join(loc_parts)
    return f"{title} {ident} {loc} {h_path} {body}".strip()


class BM25Ranker:
    def __init__(self, chunk_texts, corpus=None, k1=1.5, b=0.75):
        self.chunk_texts = chunk_texts
        self.corpus = corpus or []
        self.k1 = k1
        self.b = b
        self.idf = {}
        self.avgdl = 1.0
        self.postings = defaultdict(list)
        self.doc_len = []
        self.n_corpus = len(self.corpus)
        if self.corpus:
            self._build_corpus_index()
        else:
            self._build_global_stats()

    def _build_global_stats(self):
        df = Counter()
        total_len = 0
        n_docs = max(len(self.chunk_texts), 1)
        for t_obj in self.chunk_texts.values():
            raw = f"{' '.join(t_obj.get('hierarchy_path', []))} {t_obj.get('text', '')}"
            toks = tokenize(raw)
            total_len += len(toks)
            for term in set(toks):
                df[term] += 1
        self.avgdl = max(total_len / n_docs, 1.0)
        self.idf = {t: math.log(1.0 + (n_docs - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def _build_corpus_index(self):
        df = Counter()
        total_len = 0
        self.doc_len = [1] * self.n_corpus
        for idx, c in enumerate(self.corpus):
            toks = tokenize(format_chunk_text(c, self.chunk_texts))
            dlen = max(len(toks), 1)
            self.doc_len[idx] = dlen
            total_len += dlen
            tf = Counter(toks)
            for term, freq in tf.items():
                self.postings[term].append((idx, freq))
                df[term] += 1
        self.avgdl = max(total_len / max(self.n_corpus, 1), 1.0)
        self.idf = {t: math.log(1.0 + (self.n_corpus - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def score_corpus(self, query):
        scores = np.zeros(self.n_corpus, dtype=np.float32)
        if not self.n_corpus:
            return scores
        for qt in tokenize(query):
            plist = self.postings.get(qt)
            if not plist:
                continue
            term_idf = self.idf[qt]
            for idx, f in plist:
                denom = f + self.k1 * (1.0 - self.b + self.b * (self.doc_len[idx] / self.avgdl))
                scores[idx] += term_idf * (f * (self.k1 + 1.0)) / denom
        return scores

    def score_all_queries(self, queries):
        return np.vstack([self.score_corpus(q) for q in queries])

    def rank(self, query, candidates):
        q_tokens = tokenize(query)
        default_idf = math.log(1.0 + max(len(self.chunk_texts), 1))
        scores = []
        for c in candidates:
            tf = Counter(tokenize(format_chunk_text(c, self.chunk_texts)))
            dlen = max(sum(tf.values()), 1)
            denom = self.k1 * (1.0 - self.b + self.b * (dlen / self.avgdl))
            s = sum(
                self.idf.get(qt, default_idf) * (tf[qt] * (self.k1 + 1.0)) / (tf[qt] + denom)
                for qt in q_tokens
                if tf.get(qt, 0) > 0
            )
            scores.append(s)
        order = sorted(range(len(candidates)), key=lambda i: scores[i], reverse=True)
        return [(candidates[i], float(scores[i])) for i in order]


class TFIDFRanker:
    def __init__(self, chunk_texts, corpus):
        self.chunk_texts = chunk_texts
        self.corpus = corpus
        self.n_corpus = len(corpus)
        self.idf = {}
        self.postings = defaultdict(list)
        self.doc_norms = np.ones(self.n_corpus, dtype=np.float32)
        self._build_index()

    def _build_index(self):
        df = Counter()
        doc_tfs = []
        for c in self.corpus:
            tf = Counter(tokenize(format_chunk_text(c, self.chunk_texts)))
            doc_tfs.append(tf)
            for term in tf:
                df[term] += 1
        self.idf = {t: math.log((1.0 + self.n_corpus) / (1.0 + f)) + 1.0 for t, f in df.items()}
        for idx, tf in enumerate(doc_tfs):
            norm_sq = 0.0
            for term, freq in tf.items():
                w = (1.0 + math.log(freq)) * self.idf[term]
                self.postings[term].append((idx, w))
                norm_sq += w * w
            self.doc_norms[idx] = math.sqrt(norm_sq) if norm_sq > 0 else 1.0

    def score_corpus(self, query):
        scores = np.zeros(self.n_corpus, dtype=np.float32)
        q_tf = Counter(tokenize(query))
        q_norm_sq = 0.0
        for qt, qf in q_tf.items():
            if qt not in self.idf:
                continue
            qw = (1.0 + math.log(qf)) * self.idf[qt]
            q_norm_sq += qw * qw
            for idx, dw in self.postings.get(qt, ()):
                scores[idx] += qw * dw
        q_norm = math.sqrt(q_norm_sq) if q_norm_sq > 0 else 1.0
        return scores / (self.doc_norms * q_norm)

    def score_all_queries(self, queries):
        return np.vstack([self.score_corpus(q) for q in queries])
