import math
from datetime import datetime

def is_valid_at_time(target_time_str, effect_str, expire_str):
    if not target_time_str or not effect_str:
        return False
    try:
        t_target = datetime.strptime(target_time_str[:10], "%Y-%m-%d")
        t_eff = datetime.strptime(effect_str[:10], "%Y-%m-%d")
        if t_target < t_eff:
            return False
        if expire_str:
            t_exp = datetime.strptime(expire_str[:10], "%Y-%m-%d")
            if t_target > t_exp:
                return False
        return True
    except Exception:
        return False

def compute_ndcg(ranked_ids, true_ids, k=10):
    true_set = set(true_ids)
    if not true_set:
        return 0.0
    
    dcg = 0.0
    for i, cid in enumerate(ranked_ids[:k], 1):
        if cid in true_set:
            dcg += 1.0 / math.log2(i + 1)
            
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
    hits = len(set(ranked_ids[:k]) & true_set)
    return hits / len(true_set)

def compute_map(ranked_ids, true_ids):
    true_set = set(true_ids)
    if not true_set:
        return 0.0
    hits = 0
    sum_prec = 0.0
    for i, cid in enumerate(ranked_ids, 1):
        if cid in true_set:
            hits += 1
            sum_prec += hits / i
    return sum_prec / len(true_set)

def compute_temp_acc(ranked_candidates, target_time, k=5):
    top_k = ranked_candidates[:k]
    if not top_k:
        return 0.0
    valid_count = 0
    for cand in top_k:
        if is_valid_at_time(target_time, cand.get("effect_date"), cand.get("expire_date")):
            valid_count += 1
    return valid_count / len(top_k)

def compute_tcr(ranked_candidates, true_ids):
    true_set = set(true_ids)
    for cand in ranked_candidates:
        cid = cand.get("chunk_id")
        if cid in true_set:
            return 0.0
        if cand.get("candidate_type") == "temporal_hard_negative":
            return 1.0
    return 0.0

def evaluate_system(all_rankings, benchmark_data):
    metrics = {
        "NDCG@5": 0.0,
        "NDCG@10": 0.0,
        "MRR@10": 0.0,
        "Recall@5": 0.0,
        "Recall@10": 0.0,
        "MAP": 0.0,
        "TempAcc@5": 0.0,
        "TempAcc@10": 0.0,
        "TCR": 0.0
    }
    n = len(benchmark_data)
    if n == 0:
        return metrics

    for sample in benchmark_data:
        qid = sample["id"]
        true_ids = sample.get("true", [])
        target_time = sample.get("target_time")
        ranked_cands = all_rankings.get(qid, sample["candidates"])
        ranked_ids = [c["chunk_id"] for c in ranked_cands]

        metrics["NDCG@5"] += compute_ndcg(ranked_ids, true_ids, k=5)
        metrics["NDCG@10"] += compute_ndcg(ranked_ids, true_ids, k=10)
        metrics["MRR@10"] += compute_mrr(ranked_ids, true_ids, k=10)
        metrics["Recall@5"] += compute_recall(ranked_ids, true_ids, k=5)
        metrics["Recall@10"] += compute_recall(ranked_ids, true_ids, k=10)
        metrics["MAP"] += compute_map(ranked_ids, true_ids)
        metrics["TempAcc@5"] += compute_temp_acc(ranked_cands, target_time, k=5)
        metrics["TempAcc@10"] += compute_temp_acc(ranked_cands, target_time, k=10)
        metrics["TCR"] += compute_tcr(ranked_cands, true_ids)

    return {k: round(v / n, 4) for k, v in metrics.items()}

