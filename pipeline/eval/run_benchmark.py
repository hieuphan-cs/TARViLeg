import json
import time
import random
from pathlib import Path

from .metrics import evaluate_system
from .models.bm25 import BM25Ranker
from .models.dense import DenseRanker
from .models.hybrid import HybridRRFRanker, HybridLinearRanker
from .models.time_aware import (
    TimePromptRanker,
    HardFilterRanker,
    TEMPSGaussianRanker,
    TimelyRAGRanker,
    TARViLegRanker
)

LOCAL_BGE_M3_PATH = r"D:\TARViLeg\corpus\.cache\huggingface\hub\models--BAAI--bge-m3\snapshots\5617a9f61b028005a4858fdac845db406aefb181"

def run_benchmark():
    bench_file = Path("data/TARViLeg_benchmark.json")
    texts_file = Path("data/candidate_texts.json")
    results_json = Path("results/benchmark_results.json")
    summary_md = Path("results/benchmark_summary.md")

    with open(bench_file, "r", encoding="utf-8") as f:
        bench_data = json.load(f)
    with open(texts_file, "r", encoding="utf-8") as f:
        chunk_texts = json.load(f)

    print(f"Loaded {len(bench_data)} queries, {len(chunk_texts)} chunk texts.", flush=True)

    bm25 = BM25Ranker(chunk_texts)
    dense = DenseRanker(LOCAL_BGE_M3_PATH, chunk_texts)

    unique_candidates = []
    seen_cids = set()
    for q in bench_data:
        for c in q["candidates"]:
            cid = c["chunk_id"]
            if cid not in seen_cids:
                unique_candidates.append(c)
                seen_cids.add(cid)

    print(f"Pre-encoding {len(unique_candidates)} unique candidate chunks...", flush=True)
    t_enc = time.time()
    dense.precompute_embeddings(unique_candidates, batch_size=16)
    print(f"Pre-encoding completed in {time.time()-t_enc:.2f}s!", flush=True)

    hybrid_rrf = HybridRRFRanker(bm25, dense, rrf_k=60)
    hybrid_linear = HybridLinearRanker(bm25, dense, alpha=0.4)

    time_prompt = TimePromptRanker(dense)
    icml_bm25_gate = HardFilterRanker(bm25)
    icml_dense_gate = HardFilterRanker(dense)
    icml_hybrid_gate = HardFilterRanker(hybrid_linear)
    temps_gaussian = TEMPSGaussianRanker(dense, sigma=1.0)
    timely_rag = TimelyRAGRanker(dense, half_life_years=1.5)

    ours_tarvileg_adaptive = TARViLegRanker(hybrid_linear, mode="adaptive")
    ours_tarvileg_strict = TARViLegRanker(hybrid_linear, mode="strict")

    experiments = [
        ("Random", "Baseline", None),
        ("BM25", "Sparse Baseline", bm25),
        ("BGE-M3", "Dense Baseline", dense),
        ("Hybrid (RRF)", "Hybrid Baseline", hybrid_rrf),
        ("Hybrid (Linear)", "Hybrid Baseline", hybrid_linear),
        ("Temporal Prompting", "Literature (TempEval)", time_prompt),
        ("Date-Gated BM25", "Literature (ICML 2026)", icml_bm25_gate),
        ("Date-Gated BGE-M3", "Literature (ICML 2026)", icml_dense_gate),
        ("Date-Gated Hybrid", "Literature (ICML 2026)", icml_hybrid_gate),
        ("TEMPS (EMNLP 2026)", "Literature (Gaussian)", temps_gaussian),
        ("TimelyRAG (2026)", "Literature (Half-Life)", timely_rag),
        ("TARViLeg (Adaptive)", "Proposed (Ours)", ours_tarvileg_adaptive),
        ("TARViLeg (StrictGate)", "Proposed (Ours)", ours_tarvileg_strict),
    ]

    all_results = {}
    table_rows = []

    print(f"\nRunning benchmark across {len(experiments)} methods on {len(bench_data)} queries...\n", flush=True)

    for name, family, model_obj in experiments:
        t0 = time.time()
        rankings = {}
        random.seed(42)

        for sample in bench_data:
            qid = sample["id"]
            query = sample["query"]
            target_time = sample["target_time"]
            cands = sample["candidates"]

            if name == "Random":
                shuffled = list(cands)
                random.shuffle(shuffled)
                rankings[qid] = shuffled
            elif isinstance(model_obj, (TimePromptRanker, HardFilterRanker, TEMPSGaussianRanker, TimelyRAGRanker, TARViLegRanker)):
                ranked_pairs = model_obj.rank(query, target_time, cands)
                rankings[qid] = [c for c, _ in ranked_pairs]
            else:
                ranked_pairs = model_obj.rank(query, cands)
                rankings[qid] = [c for c, _ in ranked_pairs]

        elapsed = time.time() - t0
        latency_ms = round((elapsed / len(bench_data)) * 1000, 2)

        res = evaluate_system(rankings, bench_data)
        res["Latency_ms"] = latency_ms
        res["Family"] = family
        all_results[name] = res

        row = (
            f"| {name:<23} | {family:<23} | {res['NDCG@5']:.4f} | {res['NDCG@10']:.4f} "
            f"| {res['MRR@10']:.4f} | {res['Recall@5']:.4f} | {res['Recall@10']:.4f} "
            f"| {res['MAP']:.4f} | {res['TempAcc@5']:.4f} | {res['TempAcc@10']:.4f} "
            f"| {res['TCR']:.4f} | {latency_ms:>7.1f} |"
        )
        table_rows.append(row)
        print(f"Done: {name:<23} | NDCG@10: {res['NDCG@10']:.4f} | MRR@10: {res['MRR@10']:.4f} | TempAcc@5: {res['TempAcc@5']:.4f} | TCR: {res['TCR']:.4f}", flush=True)

    header = (
        "| Method                  | Family                  | NDCG@5 | NDCG@10 | MRR@10 | Recall@5 | Recall@10 | MAP    | TempAcc@5 | TempAcc@10 | TCR    | Latency |"
        "\n|:------------------------|:------------------------|:-------|:--------|:-------|:---------|:----------|:-------|:----------|:-----------|:-------|:--------|"
    )
    full_table = header + "\n" + "\n".join(table_rows)

    with open(results_json, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)

    with open(summary_md, "w", encoding="utf-8") as f:
        f.write("# TARViLeg Benchmark Evaluation Results\n\n")
        f.write(f"Total Test Queries: **{len(bench_data)}** | Candidate Pool Size: **K=50** | Evaluated on: **NVIDIA RTX 4050 Laptop GPU**\n\n")
        f.write("### Benchmark Leaderboard\n\n")
        f.write(full_table)
        f.write("\n\n---\n")

    print("\n" + "="*85)
    print(full_table)
    print("="*85 + "\n")

if __name__ == "__main__":
    run_benchmark()
