import re
import math
from datetime import datetime
from ..metrics import is_valid_at_time
from .hybrid import min_max_scale

def compute_temporal_distance_years(target_time_str, effect_str, expire_str):
    if not target_time_str or not effect_str:
        return 5.0
    try:
        t_target = datetime.strptime(target_time_str[:10], "%Y-%m-%d")
        t_eff = datetime.strptime(effect_str[:10], "%Y-%m-%d")
        if t_target < t_eff:
            return (t_eff - t_target).days / 365.25
        if expire_str:
            t_exp = datetime.strptime(expire_str[:10], "%Y-%m-%d")
            if t_target > t_exp:
                return (t_target - t_exp).days / 365.25
        return 0.0
    except Exception:
        return 5.0

def compute_temporal_state(target_time_str, effect_str, expire_str):
    if not target_time_str or not effect_str:
        return "unknown", 5.0
    try:
        t_target = datetime.strptime(target_time_str[:10], "%Y-%m-%d")
        t_eff = datetime.strptime(effect_str[:10], "%Y-%m-%d")
        if t_target < t_eff:
            return "future", (t_eff - t_target).days / 365.25
        if expire_str:
            t_exp = datetime.strptime(expire_str[:10], "%Y-%m-%d")
            if t_target > t_exp:
                return "expired", (t_target - t_exp).days / 365.25
        age = max(0.0, (t_target - t_eff).days / 365.25)
        return "valid", age
    except Exception:
        return "unknown", 5.0

class TimePromptRanker:
    def __init__(self, base_ranker):
        self.base_ranker = base_ranker

    def rank(self, query, target_time, candidates):
        time_prompted = f"Tại thời điểm ngày {target_time}: {query}"
        return self.base_ranker.rank(time_prompted, candidates)

class HardFilterRanker:
    def __init__(self, base_ranker):
        self.base_ranker = base_ranker

    def rank(self, query, target_time, candidates):
        base_ranked = self.base_ranker.rank(query, candidates)
        valid_cands = []
        invalid_cands = []
        for c, s in base_ranked:
            if is_valid_at_time(target_time, c.get("effect_date"), c.get("expire_date")):
                valid_cands.append((c, s))
            else:
                invalid_cands.append((c, s - 1000.0))
        return valid_cands + invalid_cands

class SoftDecayRanker:
    def __init__(self, base_ranker, decay_lambda=0.5):
        self.base_ranker = base_ranker
        self.decay_lambda = decay_lambda

    def rank(self, query, target_time, candidates):
        base_ranked = self.base_ranker.rank(query, candidates)
        adjusted = []
        for c, s in base_ranked:
            dist = compute_temporal_distance_years(target_time, c.get("effect_date"), c.get("expire_date"))
            penalty = math.exp(-self.decay_lambda * dist)
            adjusted.append((c, max(s, 0.0001) * penalty))
        adjusted.sort(key=lambda x: x[1], reverse=True)
        return adjusted

class TEMPSGaussianRanker:
    def __init__(self, base_ranker, sigma=1.0):
        self.base_ranker = base_ranker
        self.sigma = sigma

    def rank(self, query, target_time, candidates):
        base_ranked = self.base_ranker.rank(query, candidates)
        adjusted = []
        for c, s in base_ranked:
            dist = compute_temporal_distance_years(target_time, c.get("effect_date"), c.get("expire_date"))
            kernel = math.exp(-(dist ** 2) / (2.0 * (self.sigma ** 2)))
            adjusted.append((c, max(s, 0.0001) * kernel))
        adjusted.sort(key=lambda x: x[1], reverse=True)
        return adjusted

class TimelyRAGRanker:
    def __init__(self, base_ranker, half_life_years=1.5):
        self.base_ranker = base_ranker
        self.half_life_years = half_life_years

    def rank(self, query, target_time, candidates):
        base_ranked = self.base_ranker.rank(query, candidates)
        adjusted = []
        for c, s in base_ranked:
            dist = compute_temporal_distance_years(target_time, c.get("effect_date"), c.get("expire_date"))
            decay = 0.5 ** (dist / self.half_life_years)
            adjusted.append((c, max(s, 0.0001) * decay))
        adjusted.sort(key=lambda x: x[1], reverse=True)
        return adjusted

class TARViLegRanker:
    def __init__(
        self,
        hybrid_ranker,
        mode="adaptive",
        lambda_future=1.15,
        lambda_past=0.75,
        power=1.2,
    ):
        self.hybrid_ranker = hybrid_ranker
        self.bm25_ranker = hybrid_ranker.bm25_ranker
        self.dense_ranker = hybrid_ranker.dense_ranker
        self.mode = mode
        self.lambda_future = lambda_future
        self.lambda_past = lambda_past
        self.power = power
        if mode == "strict":
            self.recency_beta = 0.0
            self.gamma_future = 1e-4
            self.gamma_past = 2e-4
        else:
            self.recency_beta = 0.14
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
            overlap = len(title_words & q_words) / max(len(title_words), 1)
            bonus += 0.14 * overlap
        if self.mode == "adaptive":
            if title.startswith(("luật ", "bộ luật ", "nghị định ")):
                bonus += 0.03
        return bonus

    def _temporal_kernel(self, target_time, cand):
        state, delta = compute_temporal_state(
            target_time, cand.get("effect_date"), cand.get("expire_date")
        )
        if state == "valid":
            return 1.0 + self.recency_beta * math.exp(-0.22 * delta)
        if state == "future":
            return self.gamma_future * math.exp(-self.lambda_future * (delta ** self.power))
        if state == "expired":
            return self.gamma_past * math.exp(-self.lambda_past * (delta ** self.power))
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
            t_kernel = self._temporal_kernel(target_time, c)
            scored.append((c, base_s * t_kernel))

        scored.sort(key=lambda x: x[1], reverse=True)
        return scored
