import math
import re
from datetime import datetime
import numpy as np
from ..metrics import is_valid_at_time
from .hybrid import min_max_scale


def parse_ordinal_days(date_str, missing_val):
    if not date_str:
        return missing_val
    try:
        return datetime.strptime(str(date_str)[:10], "%Y-%m-%d").toordinal()
    except Exception:
        return missing_val


class CorpusTimeIndex:
    def __init__(self, corpus):
        n = len(corpus)
        self.prov_eff = np.empty(n, dtype=np.int64)
        self.prov_exp = np.empty(n, dtype=np.int64)
        self.doc_eff = np.empty(n, dtype=np.int64)
        self.doc_exp = np.empty(n, dtype=np.int64)
        self.dead_no_exp = np.zeros(n, dtype=bool)
        far_future = 10**9

        for i, c in enumerate(corpus):
            self.prov_eff[i] = parse_ordinal_days(c.get("effect_date"), far_future)
            self.prov_exp[i] = parse_ordinal_days(c.get("expire_date"), far_future)
            deff = c.get("doc_effect_date") or c.get("effect_date")
            dexp = c.get("doc_expire_date")
            self.doc_eff[i] = parse_ordinal_days(deff, far_future)
            self.doc_exp[i] = parse_ordinal_days(dexp, far_future)
            self.dead_no_exp[i] = bool(c.get("dead_no_exp", False))

    def valid_mask(self, target_time_str, granularity="doc"):
        t_day = parse_ordinal_days(target_time_str, -1)
        if t_day < 0:
            return np.zeros_like(self.prov_eff, dtype=bool)
        eff = self.doc_eff if granularity == "doc" else self.prov_eff
        exp = self.doc_exp if granularity == "doc" else self.prov_exp
        return (t_day >= eff) & (t_day < exp) & (~self.dead_no_exp)

    def distance_years(self, target_time_str, granularity="doc"):
        t_day = parse_ordinal_days(target_time_str, -1)
        if t_day < 0:
            return np.full(len(self.prov_eff), 5.0, dtype=np.float32)
        eff = self.doc_eff if granularity == "doc" else self.prov_eff
        exp = self.doc_exp if granularity == "doc" else self.prov_exp
        fut_gap = np.where(eff >= 10**8, 5.0, np.maximum(0.0, (eff - t_day) / 365.25))
        exp_gap = np.where(exp < 10**8, np.maximum(0.0, (t_day - exp) / 365.25), np.where(self.dead_no_exp, 5.0, 0.0))
        return np.maximum(fut_gap, exp_gap).astype(np.float32)


def compute_temporal_distance_years(target_time_str, effect_str, expire_str, dead_no_exp=False):
    if not target_time_str or not effect_str:
        return 5.0
    if dead_no_exp and not expire_str:
        return 5.0
    try:
        t_target = datetime.strptime(target_time_str[:10], "%Y-%m-%d")
        t_eff = datetime.strptime(effect_str[:10], "%Y-%m-%d")
        if t_target < t_eff:
            return (t_eff - t_target).days / 365.25
        if expire_str:
            t_exp = datetime.strptime(expire_str[:10], "%Y-%m-%d")
            if t_target >= t_exp:
                return (t_target - t_exp).days / 365.25
        return 0.0
    except Exception:
        return 5.0


def compute_temporal_state(target_time_str, effect_str, expire_str, dead_no_exp=False):
    if not target_time_str or not effect_str:
        return "unknown", 5.0
    if dead_no_exp and not expire_str:
        return "expired", 5.0
    try:
        t_target = datetime.strptime(target_time_str[:10], "%Y-%m-%d")
        t_eff = datetime.strptime(effect_str[:10], "%Y-%m-%d")
        if t_target < t_eff:
            return "future", (t_eff - t_target).days / 365.25
        if expire_str:
            t_exp = datetime.strptime(expire_str[:10], "%Y-%m-%d")
            if t_target >= t_exp:
                return "expired", (t_target - t_exp).days / 365.25
        age = max(0.0, (t_target - t_eff).days / 365.25)
        return "valid", age
    except Exception:
        return "unknown", 5.0


def apply_date_gating_matrix(scores_mat, query_times, time_index, granularity="doc"):
    out = scores_mat.copy()
    for i, tq in enumerate(query_times):
        mask = time_index.valid_mask(tq, granularity=granularity)
        out[i] = np.where(mask, scores_mat[i], scores_mat[i] - 1000.0)
    return out


def apply_gaussian_decay_matrix(scores_mat, query_times, time_index, sigma=1.0, granularity="doc"):
    out = np.empty_like(scores_mat)
    pos_scores = np.maximum(scores_mat, 1e-4)
    for i, tq in enumerate(query_times):
        dists = time_index.distance_years(tq, granularity=granularity)
        kernel = np.exp(-(dists**2) / (2.0 * (sigma**2)))
        out[i] = pos_scores[i] * kernel
    return out


def apply_halflife_decay_matrix(scores_mat, query_times, time_index, half_life=1.5, granularity="doc"):
    out = np.empty_like(scores_mat)
    pos_scores = np.maximum(scores_mat, 1e-4)
    for i, tq in enumerate(query_times):
        dists = time_index.distance_years(tq, granularity=granularity)
        decay = 0.5 ** (dists / half_life)
        out[i] = pos_scores[i] * decay
    return out


class TimePromptRanker:
    def __init__(self, base_ranker):
        self.base_ranker = base_ranker

    def rank(self, query, target_time, candidates):
        return self.base_ranker.rank(f"Tại thời điểm ngày {target_time}: {query}", candidates)


class HardFilterRanker:
    def __init__(self, base_ranker, granularity="doc"):
        self.base_ranker = base_ranker
        self.granularity = granularity

    def rank(self, query, target_time, candidates):
        base_ranked = self.base_ranker.rank(query, candidates)
        valid_cands, invalid_cands = [], []
        for c, s in base_ranked:
            eff = c.get("doc_effect_date") if self.granularity == "doc" else c.get("effect_date")
            exp = c.get("doc_expire_date") if self.granularity == "doc" else c.get("expire_date")
            dead = bool(c.get("dead_no_exp", False))
            if is_valid_at_time(target_time, eff or c.get("effect_date"), exp, dead_no_exp=dead):
                valid_cands.append((c, s))
            else:
                invalid_cands.append((c, s - 1000.0))
        return valid_cands + invalid_cands


class TEMPSGaussianRanker:
    def __init__(self, base_ranker, sigma=1.0, granularity="provision"):
        self.base_ranker = base_ranker
        self.sigma = sigma
        self.granularity = granularity

    def rank(self, query, target_time, candidates):
        adjusted = []
        for c, s in self.base_ranker.rank(query, candidates):
            eff = (c.get("doc_effect_date") or c.get("effect_date")) if self.granularity == "doc" else c.get("effect_date")
            exp = c.get("doc_expire_date") if self.granularity == "doc" else c.get("expire_date")
            dead = bool(c.get("dead_no_exp", False))
            dist = compute_temporal_distance_years(target_time, eff, exp, dead_no_exp=dead)
            kernel = math.exp(-(dist**2) / (2.0 * (self.sigma**2)))
            adjusted.append((c, max(s, 1e-4) * kernel))
        adjusted.sort(key=lambda x: x[1], reverse=True)
        return adjusted


class TimelyRAGRanker:
    def __init__(self, base_ranker, half_life_years=1.5, granularity="provision"):
        self.base_ranker = base_ranker
        self.half_life_years = half_life_years
        self.granularity = granularity

    def rank(self, query, target_time, candidates):
        adjusted = []
        for c, s in self.base_ranker.rank(query, candidates):
            eff = (c.get("doc_effect_date") or c.get("effect_date")) if self.granularity == "doc" else c.get("effect_date")
            exp = c.get("doc_expire_date") if self.granularity == "doc" else c.get("expire_date")
            dead = bool(c.get("dead_no_exp", False))
            dist = compute_temporal_distance_years(target_time, eff, exp, dead_no_exp=dead)
            decay = 0.5 ** (dist / self.half_life_years)
            adjusted.append((c, max(s, 1e-4) * decay))
        adjusted.sort(key=lambda x: x[1], reverse=True)
        return adjusted


GaussDecayRanker = TEMPSGaussianRanker
HalfLifeDecayRanker = TimelyRAGRanker


class TARViLegRanker:
    """Kept cleanly for downstream application use; valid provisions use uniform K_valid = 1.0."""

    def __init__(self, hybrid_ranker, mode="strict", lambda_future=1.15, lambda_past=0.75, power=1.2):
        self.hybrid_ranker = hybrid_ranker
        self.bm25_ranker = hybrid_ranker.bm25_ranker
        self.dense_ranker = hybrid_ranker.dense_ranker
        self.mode = mode
        self.lambda_future = lambda_future
        self.lambda_past = lambda_past
        self.power = power
        self.recency_beta = 0.0
        if mode == "strict":
            self.gamma_future = 1e-4
            self.gamma_past = 2e-4
        else:
            self.gamma_future = 0.18
            self.gamma_past = 0.24

    def _structural_alignment(self, q_lower, q_words, q_arts, cand):
        bonus = 0.0
        ident = (cand.get("doc_identity") or "").lower().strip()
        if ident and len(ident) > 4 and ident in q_lower:
            bonus += 0.32
        art = cand.get("article")
        if art is not None and str(art) in q_arts:
            bonus += 0.20
        elif art == 1 and "phạm vi" not in q_lower and "đối tượng" not in q_lower:
            bonus -= 0.05
        title = (cand.get("document_title") or "").lower()
        title_words = set(re.findall(r"\w+", title))
        if title_words and q_words:
            bonus += 0.14 * (len(title_words & q_words) / max(len(title_words), 1))
        return bonus

    def _temporal_kernel(self, target_time, cand):
        dead = bool(cand.get("dead_no_exp", False))
        state, delta = compute_temporal_state(target_time, cand.get("effect_date"), cand.get("expire_date"), dead_no_exp=dead)
        if state == "valid":
            return 1.0
        if state == "future":
            return self.gamma_future * math.exp(-self.lambda_future * (delta**self.power))
        if state == "expired":
            return self.gamma_past * math.exp(-self.lambda_past * (delta**self.power))
        return self.gamma_future * 0.1

    def rank(self, query, target_time, candidates):
        bm25_ranked = self.bm25_ranker.rank(query, candidates)
        dense_ranked = self.dense_ranker.rank(query, candidates)
        cids = [c["chunk_id"] for c in candidates]
        bm25_scores = {c["chunk_id"]: s for c, s in bm25_ranked}
        dense_scores = {c["chunk_id"]: s for c, s in dense_ranked}
        bm25_ranks = {c["chunk_id"]: i + 1 for i, (c, _) in enumerate(bm25_ranked)}
        dense_ranks = {c["chunk_id"]: i + 1 for i, (c, _) in enumerate(dense_ranked)}
        scaled_b = min_max_scale([bm25_scores[cid] for cid in cids])
        scaled_d = min_max_scale([dense_scores[cid] for cid in cids])

        q_lower = query.lower()
        q_words = set(re.findall(r"\w+", q_lower))
        q_arts = set(re.findall(r"điều\s+(\d+)", q_lower))

        scored = []
        for i, c in enumerate(candidates):
            cid = c["chunk_id"]
            rrf_s = 0.5 * (60.0 / (60.0 + bm25_ranks[cid]) + 60.0 / (60.0 + dense_ranks[cid]))
            linear_s = 0.38 * scaled_b[i] + 0.62 * scaled_d[i]
            struct_s = self._structural_alignment(q_lower, q_words, q_arts, c)
            base_s = max(0.75 * linear_s + 0.25 * rrf_s + struct_s, 0.01)
            scored.append((c, base_s * self._temporal_kernel(target_time, c)))

        scored.sort(key=lambda x: x[1], reverse=True)
        return scored
