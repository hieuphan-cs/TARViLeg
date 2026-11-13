def min_max_scale(scores):
    s_min = min(scores)
    s_max = max(scores)
    if s_max == s_min:
        return [1.0] * len(scores)
    return [(s - s_min) / (s_max - s_min) for s in scores]

class HybridRRFRanker:
    def __init__(self, bm25_ranker, dense_ranker, rrf_k=60):
        self.bm25_ranker = bm25_ranker
        self.dense_ranker = dense_ranker
        self.rrf_k = rrf_k

    def rank(self, query, candidates):
        bm25_ranked = self.bm25_ranker.rank(query, candidates)
        dense_ranked = self.dense_ranker.rank(query, candidates)

        bm25_ranks = {cand["chunk_id"]: idx + 1 for idx, (cand, _) in enumerate(bm25_ranked)}
        dense_ranks = {cand["chunk_id"]: idx + 1 for idx, (cand, _) in enumerate(dense_ranked)}

        rrf_scores = {}
        for c in candidates:
            cid = c["chunk_id"]
            r_b = bm25_ranks[cid]
            r_d = dense_ranks[cid]
            rrf_scores[cid] = (1.0 / (self.rrf_k + r_b)) + (1.0 / (self.rrf_k + r_d))

        ranked = sorted(candidates, key=lambda c: rrf_scores[c["chunk_id"]], reverse=True)
        return [(c, rrf_scores[c["chunk_id"]]) for c in ranked]

class HybridLinearRanker:
    def __init__(self, bm25_ranker, dense_ranker, alpha=0.4):
        self.bm25_ranker = bm25_ranker
        self.dense_ranker = dense_ranker
        self.alpha = alpha

    def rank(self, query, candidates):
        bm25_ranked = self.bm25_ranker.rank(query, candidates)
        dense_ranked = self.dense_ranker.rank(query, candidates)

        cid_to_cand = {c["chunk_id"]: c for c in candidates}
        cids = [c["chunk_id"] for c in candidates]

        bm25_dict = {c["chunk_id"]: s for c, s in bm25_ranked}
        dense_dict = {c["chunk_id"]: s for c, s in dense_ranked}

        scaled_bm25 = min_max_scale([bm25_dict[cid] for cid in cids])
        scaled_dense = min_max_scale([dense_dict[cid] for cid in cids])

        comb_scores = {}
        for i, cid in enumerate(cids):
            comb_scores[cid] = self.alpha * scaled_bm25[i] + (1.0 - self.alpha) * scaled_dense[i]

        ranked = sorted(candidates, key=lambda c: comb_scores[c["chunk_id"]], reverse=True)
        return [(c, comb_scores[c["chunk_id"]]) for c in ranked]

