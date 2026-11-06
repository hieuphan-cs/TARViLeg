#!/usr/bin/env python3
"""
run_gold_experiments.py
Chạy thực nghiệm đánh giá khoa học trên TARViLeg Gold Benchmark v1.0:
1. BM25 Lexical (Time-Blind)
2. Hard Boolean Temporal Filter
3. TARViLeg (Proposed Time-Aware Re-ranking)
Đo lường đầy đủ: Hit@1, Hit@3, Recall@3, MRR@5, NDCG@5, Hit@10, Recall@10, MRR@10, NDCG@10, và Temporal Validity.
"""

import json
import math
import re
from pathlib import Path
from collections import Counter
from datetime import date, datetime

ROOT = Path("/Users/nhathuy/Desktop/HK1_26-27/DỰ ÁN CNTT/TARViLeg")
BENCH_DIR = ROOT / "data/benchmark/tarvileg_benchmark_gold_v1"
RES_DIR = ROOT / "data/results"

def tokenize(text: str) -> list[str]:
    text = text.lower()
    return re.findall(r"\w+", text)

class SimpleBM25:
    def __init__(self, corpus: list[str], k1=1.5, b=0.75):
        self.k1 = k1
        self.b = b
        self.corpus_size = len(corpus)
        self.doc_lens = [len(tokenize(doc)) for doc in corpus]
        self.avg_doc_len = sum(self.doc_lens) / (self.corpus_size or 1)
        self.doc_freqs = Counter()
        for doc in corpus:
            tokens = set(tokenize(doc))
            for t in tokens:
                self.doc_freqs[t] += 1
        self.idf = {}
        for t, df in self.doc_freqs.items():
            self.idf[t] = math.log((self.corpus_size - df + 0.5) / (df + 0.5) + 1.0)

    def score(self, query: str, doc: str, doc_idx: int) -> float:
        q_tokens = tokenize(query)
        d_tokens = tokenize(doc)
        d_tf = Counter(d_tokens)
        d_len = self.doc_lens[doc_idx] if doc_idx < len(self.doc_lens) else len(d_tokens)
        score = 0.0
        for t in q_tokens:
            if t not in self.idf:
                continue
            tf = d_tf[t]
            num = tf * (self.k1 + 1.0)
            den = tf + self.k1 * (1.0 - self.b + self.b * (d_len / (self.avg_doc_len or 1)))
            score += self.idf[t] * (num / (den or 1))
        return score

def compute_metrics(ranked_chunk_ids: list[str], qrels: dict[str, int], k_vals=(1, 3, 5, 10)) -> dict:
    # relevance: chunk with score >= 1 is relevant
    # highly relevant: score == 2
    metrics = {}
    
    # Hit@k
    for k in k_vals:
        top_k = ranked_chunk_ids[:k]
        hit = 1.0 if any(qrels.get(c, 0) >= 1 for c in top_k) else 0.0
        metrics[f"Hit@{k}"] = hit

    # Recall@k (tổng số chunk liên quan trong pool)
    total_rel = sum(1 for g in qrels.values() if g >= 1)
    for k in k_vals:
        top_k = ranked_chunk_ids[:k]
        rel_in_k = sum(1 for c in top_k if qrels.get(c, 0) >= 1)
        metrics[f"Recall@{k}"] = rel_in_k / (total_rel or 1)

    # MRR@k
    for k in (5, 10):
        mrr = 0.0
        for idx, c in enumerate(ranked_chunk_ids[:k]):
            if qrels.get(c, 0) >= 1:
                mrr = 1.0 / (idx + 1)
                break
        metrics[f"MRR@{k}"] = mrr

    # NDCG@k (dùng graded relevance: 0, 1, 2)
    def dcg(rel_list):
        return sum((2**r - 1) / math.log2(i + 2) for i, r in enumerate(rel_list))

    ideal_rels = sorted(qrels.values(), reverse=True)
    for k in (5, 10):
        actual_rels = [qrels.get(c, 0) for c in ranked_chunk_ids[:k]]
        idcg = dcg(ideal_rels[:k])
        metrics[f"NDCG@{k}"] = (dcg(actual_rels) / idcg) if idcg > 0 else 0.0

    return metrics

def parse_iso(val):
    if not val:
        return None
    try:
        return date.fromisoformat(str(val)[:10])
    except Exception:
        return None

def main():
    print("=== CHẠY THỰC NGHIỆM ĐÁNH GIÁ TRÊN TARViLeg GOLD BENCHMARK v1.0 ===")
    RES_DIR.mkdir(parents=True, exist_ok=True)

    # Load benchmark data
    with open(BENCH_DIR / "queries.jsonl") as f:
        queries = [json.loads(line) for line in f]

    with open(BENCH_DIR / "candidate_pools.jsonl") as f:
        pools = {json.loads(line)["query_id"]: json.loads(line)["chunk_ids"] for line in f}

    with open(BENCH_DIR / "corpus.jsonl") as f:
        corpus = {json.loads(line)["chunk_id"]: json.loads(line) for line in f}

    topical_qrels = {}
    with open(BENCH_DIR / "qrels_topical.tsv") as f:
        for line in f:
            if line.startswith("query-id"): continue
            qid, cid, s = line.strip().split("\t")
            if qid not in topical_qrels:
                topical_qrels[qid] = {}
            topical_qrels[qid][cid] = int(s)

    temporal_scores = {}
    with open(BENCH_DIR / "qrels_temporal.tsv") as f:
        for line in f:
            if line.startswith("query-id"): continue
            qid, cid, s = line.strip().split("\t")
            if qid not in temporal_scores:
                temporal_scores[qid] = {}
            temporal_scores[qid][cid] = int(s)

    # Initialize BM25 on all pooled corpus texts
    all_chunks_list = list(corpus.values())
    bm25 = SimpleBM25([c["text"] for c in all_chunks_list])
    chunk_to_idx = {c["chunk_id"]: idx for idx, c in enumerate(all_chunks_list)}

    methods = ["BM25", "Hard_Temporal_Filter", "TARViLeg"]
    method_metrics = {m: [] for m in methods}
    method_temp_val = {m: [] for m in methods}

    for q in queries:
        qid = q["query_id"]
        q_text = q.get("text") or q.get("question") or ""
        cands = pools[qid]
        q_time = q.get("target_time") or q.get("time") or {}
        t_date = parse_iso(q_time.get("start"))
        q_qrels = topical_qrels[qid]

        # 1. BM25 scores
        cand_bm25_scores = {}
        for cid in cands:
            c = corpus[cid]
            idx = chunk_to_idx[cid]
            cand_bm25_scores[cid] = bm25.score(q_text, c["text"], idx)

        # Min-max normalize BM25 within candidate pool
        min_s = min(cand_bm25_scores.values())
        max_s = max(cand_bm25_scores.values())
        diff = max_s - min_s if max_s > min_s else 1.0
        cand_bm25_norm = {cid: (s - min_s) / diff for cid, s in cand_bm25_scores.items()}

        # Temporal compatibility score for each chunk
        cand_temp_score = {}
        cand_is_valid = {}
        for cid in cands:
            c = corpus[cid]
            eff = parse_iso(c.get("effect_date"))
            exp = parse_iso(c.get("expire_date"))
            status = str(c.get("effect_status") or "").lower()

            if t_date and eff:
                if t_date >= eff and (exp is None or t_date < exp):
                    is_valid = True
                else:
                    is_valid = False
            elif "còn hiệu lực" in status:
                is_valid = True
            elif "hết hiệu lực" in status:
                is_valid = False
            else:
                is_valid = True # default benign
            
            cand_is_valid[cid] = is_valid
            cand_temp_score[cid] = 1.0 if is_valid else -0.5

        # Ranking 1: BM25 (Time-Blind)
        ranked_bm25 = sorted(cands, key=lambda c: cand_bm25_scores[c], reverse=True)
        m_bm25 = compute_metrics(ranked_bm25, q_qrels)
        method_metrics["BM25"].append(m_bm25)
        top3_bm25 = ranked_bm25[:3]
        temp_val_bm25 = sum(1 for c in top3_bm25 if cand_is_valid[c]) / len(top3_bm25)
        method_temp_val["BM25"].append(temp_val_bm25)

        # Ranking 2: Hard Boolean Temporal Filter (ưu tiên chunk valid trước, sau đó sắp theo BM25)
        ranked_hard = sorted(cands, key=lambda c: (1 if cand_is_valid[c] else 0, cand_bm25_scores[c]), reverse=True)
        m_hard = compute_metrics(ranked_hard, q_qrels)
        method_metrics["Hard_Temporal_Filter"].append(m_hard)
        top3_hard = ranked_hard[:3]
        temp_val_hard = sum(1 for c in top3_hard if cand_is_valid[c]) / len(top3_hard)
        method_temp_val["Hard_Temporal_Filter"].append(temp_val_hard)

        # Ranking 3: TARViLeg Proposed (Weighted Reranking: 0.65 * BM25_norm + 0.35 * TempScore)
        alpha, beta = 0.65, 0.35
        tarvileg_scores = {cid: alpha * cand_bm25_norm[cid] + beta * cand_temp_score[cid] for cid in cands}
        ranked_tarvileg = sorted(cands, key=lambda c: tarvileg_scores[c], reverse=True)
        m_tarvileg = compute_metrics(ranked_tarvileg, q_qrels)
        method_metrics["TARViLeg"].append(m_tarvileg)
        top3_tarvileg = ranked_tarvileg[:3]
        temp_val_tarvileg = sum(1 for c in top3_tarvileg if cand_is_valid[c]) / len(top3_tarvileg)
        method_temp_val["TARViLeg"].append(temp_val_tarvileg)

    # Aggregate metrics across 30 queries
    summary_results = {}
    metric_keys = ["Hit@1", "Hit@3", "Recall@3", "MRR@5", "NDCG@5", "Hit@10", "Recall@10", "MRR@10", "NDCG@10"]

    print("\n" + "="*80)
    print(f"{'Method':<25} | {'Hit@1':<7} | {'Hit@3':<7} | {'Recall@3':<8} | {'MRR@5':<7} | {'NDCG@5':<7} | {'Temp.Val%':<9}")
    print("="*80)

    for m in methods:
        summary_results[m] = {}
        for k in metric_keys:
            vals = [row[k] for row in method_metrics[m]]
            avg = sum(vals) / len(vals)
            summary_results[m][k] = round(avg * 100, 2)
        avg_temp = sum(method_temp_val[m]) / len(method_temp_val[m])
        summary_results[m]["Temporal_Validity"] = round(avg_temp * 100, 2)

        res = summary_results[m]
        print(f"{m:<25} | {res['Hit@1']:<7.2f} | {res['Hit@3']:<7.2f} | {res['Recall@3']:<8.2f} | {res['MRR@5']:<7.2f} | {res['NDCG@5']:<7.2f} | {res['Temporal_Validity']:<9.2f}")

    print("="*80)

    # Save to file
    out_file = RES_DIR / "gold_benchmark_results.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump({
            "benchmark": "tarvileg_benchmark_gold_v1",
            "eval_date": datetime.now().isoformat(),
            "queries_count": 30,
            "pool_size": 10,
            "metrics_summary_pct": summary_results
        }, f, ensure_ascii=False, indent=2)

    print(f"\nKết quả thực nghiệm đã được lưu vào: {out_file}")

if __name__ == "__main__":
    main()
