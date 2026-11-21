import numpy as np


def min_max_scale(scores):
    s_min = min(scores)
    s_max = max(scores)
    if s_max == s_min:
        return [1.0] * len(scores)
    return [(s - s_min) / (s_max - s_min) for s in scores]


def min_max_scale_matrix(mat):
    s_min = mat.min(axis=1, keepdims=True)
    s_max = mat.max(axis=1, keepdims=True)
    denom = np.where(s_max > s_min, s_max - s_min, 1.0)
    return (mat - s_min) / denom


def fuse_linear_matrices(sparse_mat, dense_mat, alpha=0.4):
    s_norm = min_max_scale_matrix(sparse_mat)
    d_norm = min_max_scale_matrix(dense_mat)
    return alpha * s_norm + (1.0 - alpha) * d_norm


def fuse_rrf_matrices(sparse_mat, dense_mat, rrf_k=60):
    n_q, n_c = sparse_mat.shape
    fused = np.empty((n_q, n_c), dtype=np.float32)
    ranks_buf = np.empty(n_c, dtype=np.float32)
    rank_vals = np.arange(1, n_c + 1, dtype=np.float32)
    for i in range(n_q):
        order_s = np.argsort(-sparse_mat[i])
        ranks_buf[order_s] = 1.0 / (rrf_k + rank_vals)
        s_rrf = ranks_buf.copy()
        order_d = np.argsort(-dense_mat[i])
        ranks_buf[order_d] = 1.0 / (rrf_k + rank_vals)
        fused[i] = s_rrf + ranks_buf
    return fused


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
        rrf_scores = {
            c["chunk_id"]: (1.0 / (self.rrf_k + bm25_ranks[c["chunk_id"]]))
            + (1.0 / (self.rrf_k + dense_ranks[c["chunk_id"]]))
            for c in candidates
        }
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
        cids = [c["chunk_id"] for c in candidates]
        bm25_dict = {c["chunk_id"]: s for c, s in bm25_ranked}
        dense_dict = {c["chunk_id"]: s for c, s in dense_ranked}
        scaled_b = min_max_scale([bm25_dict[cid] for cid in cids])
        scaled_d = min_max_scale([dense_dict[cid] for cid in cids])
        comb = {cid: self.alpha * scaled_b[i] + (1.0 - self.alpha) * scaled_d[i] for i, cid in enumerate(cids)}
        ranked = sorted(candidates, key=lambda c: comb[c["chunk_id"]], reverse=True)
        return [(c, comb[c["chunk_id"]]) for c in ranked]
