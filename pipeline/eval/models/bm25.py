import re
import math
from collections import Counter

def tokenize(text):
    if not text:
        return []
    words = re.findall(r"\w+", text.lower())
    bigrams = [f"{words[i]}_{words[i+1]}" for i in range(len(words) - 1)]
    return words + bigrams

def format_chunk_text(candidate, chunk_texts):
    cid = candidate["chunk_id"]
    t_obj = chunk_texts.get(cid, {})
    title = candidate.get("document_title", "")
    ident = candidate.get("doc_identity", "")
    art = candidate.get("article")
    cl = candidate.get("clause")
    pt = candidate.get("point")
    h_path = " ".join(t_obj.get("hierarchy_path", [])[1:])
    body = t_obj.get("text", "")
    loc = f"Điều {art or ''} khoản {cl or ''} điểm {pt or ''}".strip()
    return f"{title} {ident} {loc} {h_path} {body}".strip()

class BM25Ranker:
    def __init__(self, chunk_texts, k1=1.5, b=0.75):
        self.chunk_texts = chunk_texts
        self.k1 = k1
        self.b = b
        self.doc_tf = {}
        self.doc_len = {}
        self.idf = {}
        self.avgdl = 1.0
        self._build_global_stats()

    def _build_global_stats(self):
        df = Counter()
        total_len = 0
        n_docs = max(len(self.chunk_texts), 1)
        for cid, t_obj in self.chunk_texts.items():
            h_path = " ".join(t_obj.get("hierarchy_path", []))
            raw = f"{h_path} {t_obj.get('text', '')}"
            toks = tokenize(raw)
            tf = Counter(toks)
            self.doc_tf[cid] = tf
            self.doc_len[cid] = len(toks)
            total_len += len(toks)
            for term in tf:
                df[term] += 1
        self.avgdl = max(total_len / n_docs, 1.0)
        for term, freq in df.items():
            self.idf[term] = math.log(1.0 + (n_docs - freq + 0.5) / (freq + 0.5))

    def _get_cand_tf(self, candidate):
        cid = candidate["chunk_id"]
        full_toks = tokenize(format_chunk_text(candidate, self.chunk_texts))
        return Counter(full_toks), max(len(full_toks), 1)

    def rank(self, query, candidates):
        q_tokens = tokenize(query)
        scores = []
        default_idf = math.log(1.0 + len(self.chunk_texts))
        for c in candidates:
            tf, dlen = self._get_cand_tf(c)
            norm_denom = self.k1 * (1.0 - self.b + self.b * (dlen / self.avgdl))
            s = 0.0
            for qt in q_tokens:
                f = tf.get(qt, 0)
                if f > 0:
                    term_idf = self.idf.get(qt, default_idf)
                    s += term_idf * (f * (self.k1 + 1.0)) / (f + norm_denom)
            scores.append(s)

        ranked_indices = sorted(range(len(candidates)), key=lambda i: scores[i], reverse=True)
        return [(candidates[i], float(scores[i])) for i in ranked_indices]
