import math
import random
from datetime import datetime


def is_valid_at_time(target_time_str, effect_str, expire_str, dead_no_exp=False):
    if dead_no_exp or not target_time_str or not effect_str:
        return False
    try:
        t_target = datetime.strptime(target_time_str[:10], "%Y-%m-%d")
        t_eff = datetime.strptime(effect_str[:10], "%Y-%m-%d")
        if t_target < t_eff:
            return False
        if expire_str:
            t_exp = datetime.strptime(expire_str[:10], "%Y-%m-%d")
            if t_target >= t_exp:
                return False
        return True
    except Exception:
        return False


def classify_temporal_violation(target_time_str, cand):
    eff = cand.get("effect_date")
    exp = cand.get("expire_date")
    dead = bool(cand.get("dead_no_exp", False))
    if is_valid_at_time(target_time_str, eff, exp, dead):
        return None
    doc_eff = cand.get("doc_effect_date") or eff
    doc_exp = cand.get("doc_expire_date")
    if is_valid_at_time(target_time_str, doc_eff, doc_exp, dead):
        return "partial_amend"
    if not target_time_str or not doc_eff:
        return "expired"
    try:
        t_target = datetime.strptime(target_time_str[:10], "%Y-%m-%d")
        t_doc_eff = datetime.strptime(doc_eff[:10], "%Y-%m-%d")
        if t_target < t_doc_eff:
            return "premature"
    except Exception:
        pass
    return "expired"


def compute_ndcg(ranked_ids, true_ids, k=10):
    true_set = set(true_ids)
    if not true_set:
        return 0.0
    dcg = sum(1.0 / math.log2(i + 1) for i, cid in enumerate(ranked_ids[:k], 1) if cid in true_set)
    idcg = sum(1.0 / math.log2(i + 1) for i in range(1, min(k, len(true_set)) + 1))
    return dcg / idcg if idcg > 0 else 0.0


def compute_mrr(ranked_ids, true_ids, k=10):
    true_set = set(true_ids)
    for i, cid in enumerate(ranked_ids[:k], 1):
        if cid in true_set:
            return 1.0 / i
    return 0.0


def compute_recall(ranked_ids, true_ids, k=10):
    true_set = set(true_ids)
    if not true_set:
        return 0.0
    return len(set(ranked_ids[:k]) & true_set) / len(true_set)


def compute_map(ranked_ids, true_ids, k=100):
    true_set = set(true_ids)
    if not true_set:
        return 0.0
    hits = 0
    sum_prec = 0.0
    for i, cid in enumerate(ranked_ids[:k], 1):
        if cid in true_set:
            hits += 1
            sum_prec += hits / i
    return sum_prec / len(true_set)


def compute_hit_at_k(ranked_ids, true_ids, k=10):
    true_set = set(true_ids)
    if not true_set:
        return 0.0
    return 1.0 if any(cid in true_set for cid in ranked_ids[:k]) else 0.0


def compute_first_clean_hit_at_k(ranked_candidates, true_ids, target_time, k=10):
    top_k = ranked_candidates[:k]
    true_set = set(true_ids)
    if not top_k or not true_set:
        return 0.0
    for c in top_k:
        if c["chunk_id"] in true_set:
            return 1.0
        if not is_valid_at_time(target_time, c.get("effect_date"), c.get("expire_date"), c.get("dead_no_exp", False)):
            return 0.0
    return 0.0


def compute_weighted_tvr(ranked_candidates, target_time, k=10):
    top_k = ranked_candidates[:k]
    if not top_k:
        return 0.0
    num = 0.0
    den = 0.0
    for i, c in enumerate(top_k, 1):
        w = 1.0 / math.log2(i + 1)
        den += w
        if not is_valid_at_time(target_time, c.get("effect_date"), c.get("expire_date"), c.get("dead_no_exp", False)):
            num += w
    return num / den if den > 0 else 0.0


def compute_ndcg_min(ranked_candidates, true_ids, target_time, k=10, penalty=0.25):
    """Bounded signed-gain nDCG_min (Carmel et al., SIGIR 2022) in [0, 1]."""
    top_k = ranked_candidates[:k]
    true_set = set(true_ids)
    if not top_k or not true_set:
        return 0.0
    m = len(top_k)
    sdcg = 0.0
    wdcg = 0.0
    for i, c in enumerate(top_k, 1):
        disc = 1.0 / math.log2(i + 1)
        wdcg -= penalty * disc
        if c["chunk_id"] in true_set:
            gain = 1.0
        elif is_valid_at_time(target_time, c.get("effect_date"), c.get("expire_date"), c.get("dead_no_exp", False)):
            gain = 0.0
        else:
            gain = -penalty
        sdcg += gain * disc
    idcg = sum(1.0 / math.log2(i + 1) for i in range(1, min(m, len(true_set)) + 1))
    denom = idcg - wdcg
    if denom <= 0:
        return 0.0
    return max(0.0, min(1.0, (sdcg - wdcg) / denom))


def compute_harm_discounted_ndcg(ranked_candidates, true_ids, target_time, k=10):
    """Rank-weighted relevance penalized smoothly by rank-weighted temporal violations."""
    ranked_ids = [c["chunk_id"] for c in ranked_candidates]
    ndcg = compute_ndcg(ranked_ids, true_ids, k=k)
    wtvr = compute_weighted_tvr(ranked_candidates, target_time, k=k)
    return ndcg * (1.0 - wtvr)


def compute_tvr(ranked_candidates, target_time, k=10):
    top_k = ranked_candidates[:k]
    if not top_k:
        return 0.0
    invalid = sum(
        1
        for c in top_k
        if not is_valid_at_time(target_time, c.get("effect_date"), c.get("expire_date"), c.get("dead_no_exp", False))
    )
    return invalid / len(top_k)


def compute_tvr_breakdown(ranked_candidates, target_time, k=10):
    top_k = ranked_candidates[:k]
    if not top_k:
        return {"TVR": 0.0, "TVR_expired": 0.0, "TVR_premature": 0.0, "TVR_partial_amend": 0.0}
    counts = {"expired": 0, "premature": 0, "partial_amend": 0}
    for c in top_k:
        v = classify_temporal_violation(target_time, c)
        if v is not None:
            counts[v] += 1
    n_k = len(top_k)
    total = counts["expired"] + counts["premature"] + counts["partial_amend"]
    return {
        "TVR": total / n_k,
        "TVR_expired": counts["expired"] / n_k,
        "TVR_premature": counts["premature"] / n_k,
        "TVR_partial_amend": counts["partial_amend"] / n_k,
    }


def compute_success_at_k(ranked_candidates, true_ids, target_time, k=10):
    top_k = ranked_candidates[:k]
    if not top_k or not true_ids:
        return 0.0
    true_set = set(true_ids)
    has_hit = any(c["chunk_id"] in true_set for c in top_k)
    zero_tvr = all(
        is_valid_at_time(target_time, c.get("effect_date"), c.get("expire_date"), c.get("dead_no_exp", False))
        for c in top_k
    )
    return 1.0 if (has_hit and zero_tvr) else 0.0


def compute_tcr(ranked_candidates, true_ids, target_time, k=100):
    true_set = set(true_ids)
    for c in ranked_candidates[:k]:
        if c["chunk_id"] in true_set:
            return 0.0
        if not is_valid_at_time(target_time, c.get("effect_date"), c.get("expire_date"), c.get("dead_no_exp", False)):
            return 1.0
    return 0.0


def evaluate_system(all_rankings, benchmark_data, return_per_query=False):
    keys = [
        "NDCG@5",
        "NDCG@10",
        "MRR@10",
        "Hit@10",
        "Recall@10",
        "Recall@20",
        "Recall@100",
        "MAP@100",
        "FirstCleanHit@10",
        "HD_NDCG@10",
        "nDCG_min@10",
        "wTVR@10",
        "Success@10",
        "TVR@5",
        "TVR@10",
        "TVR@10_expired",
        "TVR@10_premature",
        "TVR@10_partial_amend",
        "TCR",
    ]
    per_query = {k: [] for k in keys}
    n = len(benchmark_data)
    if n == 0:
        summary = {k: 0.0 for k in keys}
        return (summary, per_query) if return_per_query else summary

    for sample in benchmark_data:
        qid = sample["id"]
        ranked_cands = all_rankings[qid] if qid in all_rankings else all_rankings[str(qid)]
        true_ids = sample.get("true", [])
        target_time = sample.get("target_time")
        ranked_ids = [c["chunk_id"] for c in ranked_cands]
        tvr10 = compute_tvr_breakdown(ranked_cands, target_time, k=10)

        row_vals = {
            "NDCG@5": compute_ndcg(ranked_ids, true_ids, k=5),
            "NDCG@10": compute_ndcg(ranked_ids, true_ids, k=10),
            "MRR@10": compute_mrr(ranked_ids, true_ids, k=10),
            "Hit@10": compute_hit_at_k(ranked_ids, true_ids, k=10),
            "Recall@10": compute_recall(ranked_ids, true_ids, k=10),
            "Recall@20": compute_recall(ranked_ids, true_ids, k=20),
            "Recall@100": compute_recall(ranked_ids, true_ids, k=100),
            "MAP@100": compute_map(ranked_ids, true_ids, k=100),
            "FirstCleanHit@10": compute_first_clean_hit_at_k(ranked_cands, true_ids, target_time, k=10),
            "HD_NDCG@10": compute_harm_discounted_ndcg(ranked_cands, true_ids, target_time, k=10),
            "nDCG_min@10": compute_ndcg_min(ranked_cands, true_ids, target_time, k=10),
            "wTVR@10": compute_weighted_tvr(ranked_cands, target_time, k=10),
            "Success@10": compute_success_at_k(ranked_cands, true_ids, target_time, k=10),
            "TVR@5": compute_tvr(ranked_cands, target_time, k=5),
            "TVR@10": tvr10["TVR"],
            "TVR@10_expired": tvr10["TVR_expired"],
            "TVR@10_premature": tvr10["TVR_premature"],
            "TVR@10_partial_amend": tvr10["TVR_partial_amend"],
            "TCR": compute_tcr(ranked_cands, true_ids, target_time, k=100),
        }
        for k, val in row_vals.items():
            per_query[k].append(val)

    summary = {k: round(sum(per_query[k]) / n, 4) for k in keys}
    return (summary, per_query) if return_per_query else summary


def _safe_parse_date(date_str):
    if not date_str:
        return None
    try:
        return datetime.strptime(str(date_str)[:10], "%Y-%m-%d")
    except Exception:
        return None


def evaluate_temporal_resolver(benchmark_data):
    """Evaluate the independent test-time temporal resolver (predicted_target_time) against target_time."""
    def _eval_subset(items):
        n = len(items)
        if n == 0:
            return {"N": 0, "Exact_Day": 0.0, "Exact_Month": 0.0, "Exact_Year": 0.0, "MAE_days": 0.0, "MAE_years": 0.0}
        ex_d = ex_m = ex_y = 0
        errs = []
        for s in items:
            gold_t = str(s.get("target_time") or "")[:10]
            pred_t = str(s.get("predicted_target_time") or s.get("published_at") or "")[:10]
            if gold_t == pred_t and len(gold_t) == 10:
                ex_d += 1
            if gold_t[:7] == pred_t[:7] and len(gold_t) >= 7:
                ex_m += 1
            if gold_t[:4] == pred_t[:4] and len(gold_t) >= 4:
                ex_y += 1
            dg, dp = _safe_parse_date(gold_t), _safe_parse_date(pred_t)
            if dg is not None and dp is not None:
                errs.append(abs((dg - dp).days))
        mae_d = sum(errs) / len(errs) if errs else 0.0
        return {
            "N": n,
            "Exact_Day": round(ex_d / n, 4),
            "Exact_Month": round(ex_m / n, 4),
            "Exact_Year": round(ex_y / n, 4),
            "MAE_days": round(mae_d, 2),
            "MAE_years": round(mae_d / 365.25, 4),
        }

    n = len(benchmark_data)
    if n == 0:
        return {"resolver_is_independent": False, "overall": _eval_subset([])}

    is_indep = all(
        bool(s.get("temporal_resolver")) and s.get("temporal_resolver") != "stage1_construction"
        for s in benchmark_data
    )

    tp = fp = fn = tn = 0
    for s in benchmark_data:
        g_type = s.get("target_time_type", "query_time")
        p_type = s.get("predicted_target_time_type") or s.get("stage1_predicted_type") or "query_time"
        if g_type == "event_time" and p_type == "event_time":
            tp += 1
        elif g_type != "event_time" and p_type == "event_time":
            fp += 1
        elif g_type == "event_time" and p_type != "event_time":
            fn += 1
        else:
            tn += 1

    ev_prec = tp / (tp + fp) if (tp + fp) else 0.0
    ev_rec = tp / (tp + fn) if (tp + fn) else 0.0
    ev_f1 = (2 * ev_prec * ev_rec / (ev_prec + ev_rec)) if (ev_prec + ev_rec) else 0.0
    qt_prec = tn / (tn + fn) if (tn + fn) else 0.0
    qt_rec = tn / (tn + fp) if (tn + fp) else 0.0
    qt_f1 = (2 * qt_prec * qt_rec / (qt_prec + qt_rec)) if (qt_prec + qt_rec) else 0.0

    overall = _eval_subset(benchmark_data)
    overall.update({
        "Regime_Acc": round((tp + tn) / n, 4),
        "Regime_Macro_F1": round((ev_f1 + qt_f1) / 2.0, 4),
        "Event_Precision": round(ev_prec, 4),
        "Event_Recall": round(ev_rec, 4),
        "Event_F1": round(ev_f1, 4),
    })
    return {
        "resolver_is_independent": is_indep,
        "overall": overall,
        "query_time": _eval_subset([s for s in benchmark_data if s.get("target_time_type") == "query_time"]),
        "event_time": _eval_subset([s for s in benchmark_data if s.get("target_time_type") == "event_time"]),
    }


def evaluate_stage1_predictions(benchmark_data):
    """Backward-compatible alias delegating to evaluate_temporal_resolver."""
    return evaluate_temporal_resolver(benchmark_data)


def paired_bootstrap_test(scores_a, scores_b, n_boot=2000, seed=42):
    n = len(scores_a)
    if n == 0 or n != len(scores_b):
        return {"mean_diff": 0.0, "ci95_low": 0.0, "ci95_high": 0.0, "p_value": 1.0}
    diffs = [a - b for a, b in zip(scores_a, scores_b)]
    obs = sum(diffs) / n
    rng = random.Random(seed)
    boot_means = []
    ge_zero = 0
    le_zero = 0
    for _ in range(n_boot):
        s = sum(diffs[rng.randrange(n)] for _ in range(n)) / n
        boot_means.append(s)
        if s >= 0.0:
            ge_zero += 1
        if s <= 0.0:
            le_zero += 1
    boot_means.sort()
    p_val = min(1.0, 2.0 * min(ge_zero, le_zero) / n_boot)
    return {
        "mean_diff": round(obs, 4),
        "ci95_low": round(boot_means[int(0.025 * n_boot)], 4),
        "ci95_high": round(boot_means[min(n_boot - 1, int(0.975 * n_boot))], 4),
        "p_value": round(max(p_val, 1.0 / n_boot), 4),
    }


def wilcoxon_signed_rank_p(scores_a, scores_b):
    try:
        from scipy.stats import wilcoxon
        diffs = [a - b for a, b in zip(scores_a, scores_b) if abs(a - b) > 1e-12]
        if len(diffs) < 2:
            return 1.0
        _, p = wilcoxon(diffs, zero_method="wilcox")
        return round(float(p), 4)
    except Exception:
        diffs = [a - b for a, b in zip(scores_a, scores_b) if abs(a - b) > 1e-12]
        n = len(diffs)
        if n < 2:
            return 1.0
        ranked = sorted(enumerate(abs(d) for d in diffs), key=lambda x: x[1])
        ranks = [0.0] * n
        i = 0
        while i < n:
            j = i
            while j + 1 < n and ranked[j + 1][1] == ranked[i][1]:
                j += 1
            avg_rank = (i + j + 2) / 2.0
            for k in range(i, j + 1):
                ranks[ranked[k][0]] = avg_rank
            i = j + 1
        w_pos = sum(ranks[idx] for idx, d in enumerate(diffs) if d > 0)
        mean_w = n * (n + 1) / 4.0
        std_w = math.sqrt(n * (n + 1) * (2 * n + 1) / 24.0)
        if std_w <= 0:
            return 1.0
        z = (abs(w_pos - mean_w) - 0.5) / std_w
        p = math.erfc(max(z, 0.0) / math.sqrt(2.0))
        return round(min(1.0, p), 4)


def holm_bonferroni_adjust(p_values):
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate(p_values), key=lambda x: x[1])
    adjusted = [0.0] * m
    running_max = 0.0
    for rank, (orig_idx, p) in enumerate(indexed):
        adj = (m - rank) * p
        running_max = max(running_max, adj)
        adjusted[orig_idx] = round(min(1.0, running_max), 4)
    return adjusted
