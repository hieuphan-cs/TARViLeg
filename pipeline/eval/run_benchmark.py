import json
import random
import time
from pathlib import Path
import numpy as np

from .metrics import (
    evaluate_system,
    evaluate_temporal_resolver,
    holm_bonferroni_adjust,
    paired_bootstrap_test,
    wilcoxon_signed_rank_p,
)
from .temporal_resolver import RuleBasedTemporalResolver, build_perturbed_times
from .models.bm25 import BM25Ranker, TFIDFRanker
from .models.dense import DenseRanker
from .models.hybrid import fuse_linear_matrices, fuse_rrf_matrices
from .models.time_aware import (
    CorpusTimeIndex,
    apply_date_gating_matrix,
    apply_gaussian_decay_matrix,
    apply_halflife_decay_matrix,
)

LOCAL_BGE_M3_PATH = r"D:\TARViLeg\corpus\.cache\huggingface\hub\models--BAAI--bge-m3\snapshots\5617a9f61b028005a4858fdac845db406aefb181"
LOCAL_MINILM_PATH = r"C:\Users\phant\.cache\huggingface\hub\models--sentence-transformers--paraphrase-multilingual-MiniLM-L12-v2\snapshots\e8f8c211226b894fcb81acc59f3b34ba3efd5f42"


def apply_oracle_valid_slice_matrix(scores_mat, oracle_times, time_index, granularity="provision"):
    out = np.empty_like(scores_mat, dtype=np.float32)
    for i, tq in enumerate(oracle_times):
        mask = time_index.valid_mask(tq, granularity=granularity)
        out[i] = np.where(mask, scores_mat[i], -1e9)
    return out


def extract_top_k_rankings(scores_mat, bench_data, corpus, top_k=100):
    rankings = {}
    n_c = len(corpus)
    k = min(top_k, n_c)
    for i, sample in enumerate(bench_data):
        row = scores_mat[i]
        idx = np.argpartition(-row, k - 1)[:k] if k < n_c else np.arange(n_c)
        idx = idx[np.argsort(-row[idx])]
        rankings[sample["id"]] = [corpus[int(j)] for j in idx]
    return rankings


def measure_encoding_and_scoring(name, fn):
    t0 = time.time()
    out = fn()
    return out, time.time() - t0


def run_benchmark():
    bench_file = Path("data/TARViLeg_benchmark.json")
    corpus_file = Path("data/retrieval_corpus.json")
    texts_file = Path("data/candidate_texts.json")
    results_json = Path("results/benchmark_results.json")
    summary_md = Path("results/benchmark_summary.md")
    results_json.parent.mkdir(parents=True, exist_ok=True)

    with open(bench_file, "r", encoding="utf-8") as f:
        bench_data = json.load(f)
    with open(corpus_file, "r", encoding="utf-8") as f:
        corpus = json.load(f)
    with open(texts_file, "r", encoding="utf-8") as f:
        chunk_texts = json.load(f)

    queries = [s["query"] for s in bench_data]
    resolver = RuleBasedTemporalResolver()
    pred_times = []
    for s in bench_data:
        if s.get("temporal_resolver") and s.get("temporal_resolver") != "stage1_construction" and s.get("predicted_target_time"):
            pred_times.append(s["predicted_target_time"])
        else:
            res_t = resolver.resolve(s["query"], s.get("published_at"))
            s["predicted_target_time"] = res_t["predicted_target_time"]
            s["predicted_target_time_type"] = res_t["predicted_target_time_type"]
            s["temporal_resolver"] = res_t["resolver"]
            pred_times.append(res_t["predicted_target_time"])
    oracle_times = [s["target_time"] for s in bench_data]
    n_q = len(bench_data)
    n_c = len(corpus)
    print(f"Loaded {n_q} queries | Shared Retrieval Corpus: {n_c} chunks | Chunk texts: {len(chunk_texts)}", flush=True)

    time_index = CorpusTimeIndex(corpus)

    # 1. Sparse Baselines
    t0 = time.time()
    tfidf = TFIDFRanker(chunk_texts, corpus)
    scores_tfidf = tfidf.score_all_queries(queries)
    t_tfidf = time.time() - t0

    t0 = time.time()
    bm25 = BM25Ranker(chunk_texts, corpus=corpus, k1=1.5, b=0.75)
    scores_bm25 = bm25.score_all_queries(queries)
    t_bm25 = time.time() - t0
    print(f"Sparse scoring completed (TF-IDF {t_tfidf:.2f}s, BM25 {t_bm25:.2f}s).", flush=True)

    # 2. Dense Backbone 1: Multilingual-MiniLM-L12
    print("Encoding corpus & queries with mMiniLM-L12...", flush=True)
    minilm = DenseRanker(LOCAL_MINILM_PATH, chunk_texts, max_seq_length=384)
    minilm.encode_corpus(corpus, batch_size=64)
    t0 = time.time()
    scores_minilm = minilm.score_all_queries(queries, batch_size=64)
    t_minilm = time.time() - t0
    tp_queries_pred = [f"Tại thời điểm ngày {t}: {q}" for q, t in zip(queries, pred_times)]
    scores_minilm_tp = minilm.score_all_queries(tp_queries_pred, batch_size=64)
    minilm.release()
    print(f"mMiniLM-L12 completed in {t_minilm:.2f}s.", flush=True)

    # 3. Dense Backbone 2: BGE-M3
    print("Encoding corpus & queries with BGE-M3...", flush=True)
    bge = DenseRanker(LOCAL_BGE_M3_PATH, chunk_texts, max_seq_length=512)
    bge.encode_corpus(corpus, batch_size=16)
    t0 = time.time()
    scores_bge = bge.score_all_queries(queries, batch_size=16)
    t_bge = time.time() - t0
    scores_bge_tp = bge.score_all_queries(tp_queries_pred, batch_size=16)
    bge.release()
    print(f"BGE-M3 completed in {t_bge:.2f}s.", flush=True)

    # 4. Hybrid Baselines
    scores_rrf_minilm = fuse_rrf_matrices(scores_bm25, scores_minilm, rrf_k=60)
    scores_lin_minilm = fuse_linear_matrices(scores_bm25, scores_minilm, alpha=0.4)
    scores_rrf_bge = fuse_rrf_matrices(scores_bm25, scores_bge, rrf_k=60)
    scores_lin_bge = fuse_linear_matrices(scores_bm25, scores_bge, alpha=0.4)

    # Random rankings over full corpus
    rng = random.Random(42)
    rand_rankings = {}
    corpus_indices = list(range(n_c))
    for s in bench_data:
        rand_rankings[s["id"]] = [corpus[j] for j in rng.sample(corpus_indices, min(100, n_c))]

    experiments = [
        ("Random", "Reference", "Text-Only", None, 0.0),
        ("TF-IDF", "Sparse", "Text-Only", scores_tfidf, t_tfidf),
        ("BM25", "Sparse", "Text-Only", scores_bm25, t_bm25),
        ("mMiniLM-L12", "Dense (384-d)", "Text-Only", scores_minilm, t_minilm),
        ("BGE-M3", "Dense (1024-d)", "Text-Only", scores_bge, t_bge),
        ("Hybrid-RRF (mMiniLM)", "Hybrid", "Text-Only", scores_rrf_minilm, t_bm25 + t_minilm),
        ("Hybrid-Lin (mMiniLM)", "Hybrid", "Text-Only", scores_lin_minilm, t_bm25 + t_minilm),
        ("Hybrid-RRF (BGE-M3)", "Hybrid", "Text-Only", scores_rrf_bge, t_bm25 + t_bge),
        ("Hybrid-Lin (BGE-M3)", "Hybrid", "Text-Only", scores_lin_bge, t_bm25 + t_bge),
        ("TempPrompt (mMiniLM)", "Temp. Prompt", "Text-Only", scores_minilm_tp, t_minilm),
        ("TempPrompt (BGE-M3)", "Temp. Prompt", "Text-Only", scores_bge_tp, t_bge),
        ("GaussDecay (mMiniLM)", "Doc GaussDecay", "Metadata-Aware (Doc)", apply_gaussian_decay_matrix(scores_minilm, pred_times, time_index, sigma=1.0, granularity="doc"), t_minilm),
        ("GaussDecay (BGE-M3)", "Doc GaussDecay", "Metadata-Aware (Doc)", apply_gaussian_decay_matrix(scores_bge, pred_times, time_index, sigma=1.0, granularity="doc"), t_bge),
        ("HalfLifeDecay (BGE-M3)", "Doc HalfLifeDecay", "Metadata-Aware (Doc)", apply_halflife_decay_matrix(scores_bge, pred_times, time_index, half_life=1.5, granularity="doc"), t_bge),
        ("Prov-GaussDecay (BGE-M3)", "Prov GaussDecay", "Metadata-Aware (Provision)", apply_gaussian_decay_matrix(scores_bge, pred_times, time_index, sigma=1.0, granularity="provision"), t_bge),
        ("Prov-HalfLifeDecay (BGE-M3)", "Prov HalfLifeDecay", "Metadata-Aware (Provision)", apply_halflife_decay_matrix(scores_bge, pred_times, time_index, half_life=1.5, granularity="provision"), t_bge),
        ("Prov-GaussDecay (Hybrid)", "Prov GaussDecay", "Metadata-Aware (Provision)", apply_gaussian_decay_matrix(scores_lin_bge, pred_times, time_index, sigma=1.0, granularity="provision"), t_bm25 + t_bge),
        ("Prov-HalfLifeDecay (Hybrid)", "Prov HalfLifeDecay", "Metadata-Aware (Provision)", apply_halflife_decay_matrix(scores_lin_bge, pred_times, time_index, half_life=1.5, granularity="provision"), t_bm25 + t_bge),
        ("Date-Gated BM25", "Doc-Gated (t_hat)", "Metadata-Aware (Doc)", apply_date_gating_matrix(scores_bm25, pred_times, time_index, granularity="doc"), t_bm25),
        ("Date-Gated mMiniLM", "Doc-Gated (t_hat)", "Metadata-Aware (Doc)", apply_date_gating_matrix(scores_minilm, pred_times, time_index, granularity="doc"), t_minilm),
        ("Date-Gated BGE-M3", "Doc-Gated (t_hat)", "Metadata-Aware (Doc)", apply_date_gating_matrix(scores_bge, pred_times, time_index, granularity="doc"), t_bge),
        ("Date-Gated Hybrid", "Doc-Gated (t_hat)", "Metadata-Aware (Doc)", apply_date_gating_matrix(scores_lin_bge, pred_times, time_index, granularity="doc"), t_bm25 + t_bge),
        ("Prov-Gated BM25", "Prov-Gated (t_hat)", "Metadata-Aware (Provision)", apply_date_gating_matrix(scores_bm25, pred_times, time_index, granularity="provision"), t_bm25),
        ("Prov-Gated mMiniLM", "Prov-Gated (t_hat)", "Metadata-Aware (Provision)", apply_date_gating_matrix(scores_minilm, pred_times, time_index, granularity="provision"), t_minilm),
        ("Prov-Gated BGE-M3", "Prov-Gated (t_hat)", "Metadata-Aware (Provision)", apply_date_gating_matrix(scores_bge, pred_times, time_index, granularity="provision"), t_bge),
        ("Prov-Gated Hybrid", "Prov-Gated (t_hat)", "Metadata-Aware (Provision)", apply_date_gating_matrix(scores_lin_bge, pred_times, time_index, granularity="provision"), t_bm25 + t_bge),
    ]

    all_results = {}
    per_query_store = {}
    table_rows = []
    for name, family, input_group, mat, base_sec in experiments:
        t_eval0 = time.time()
        rankings = rand_rankings if mat is None else extract_top_k_rankings(mat, bench_data, corpus, top_k=100)
        res, pq = evaluate_system(rankings, bench_data, return_per_query=True)
        latency_ms = round(((base_sec + (time.time() - t_eval0)) / n_q) * 1000, 2)
        res["Latency_ms"] = latency_ms
        res["Family"] = family
        res["Input_Group"] = input_group
        all_results[name] = res
        per_query_store[name] = pq
        table_rows.append(
            f"| {name:<27} | {input_group:<25} | {res['NDCG@10']:.4f} | {res['Hit@10']:.4f} "
            f"| {res['FirstCleanHit@10']:.4f} | {res['HD_NDCG@10']:.4f} | {res['nDCG_min@10']:.4f} "
            f"| {res['Success@10']:.4f} | {res['TVR@10']:.4f} | {res['wTVR@10']:.4f} | {res['TCR']:.4f} | {latency_ms:>5.1f} |"
        )
        print(
            f"Done: {name:<27} | NDCG@10: {res['NDCG@10']:.4f} | Hit@10: {res['Hit@10']:.4f} "
            f"| FCH@10: {res['FirstCleanHit@10']:.4f} | HD-NDCG: {res['HD_NDCG@10']:.4f} "
            f"| nDCG_min: {res['nDCG_min@10']:.4f} | TVR@10: {res['TVR@10']:.4f}",
            flush=True,
        )

    # Decoupled Evaluation 1: Independent Test-Time Temporal Resolution Metrics
    stage1_eval = evaluate_temporal_resolver(bench_data)
    aq_exact = sum(
        1 for s in bench_data
        if str(s.get("target_time") or "")[:10] == str(s.get("published_at") or "")[:10]
    )
    aq_reg = sum(1 for s in bench_data if s.get("target_time_type") != "event_time")
    stage1_eval["always_query_time_baseline"] = {
        "N": n_q,
        "Exact_Day": round(aq_exact / max(n_q, 1), 4),
        "Regime_Acc": round(aq_reg / max(n_q, 1), 4),
    }

    # Decoupled Evaluation 2: Oracle Valid-Slice Upper Bound (Pure Semantic within M_valid(t*))
    oracle_slice_specs = [
        ("TF-IDF [Valid-Slice]", scores_tfidf),
        ("BM25 [Valid-Slice]", scores_bm25),
        ("mMiniLM-L12 [Valid-Slice]", scores_minilm),
        ("BGE-M3 [Valid-Slice]", scores_bge),
        ("Hybrid-Lin (BGE-M3) [Valid-Slice]", scores_lin_bge),
    ]
    oracle_valid_results = {}
    for label, mat in oracle_slice_specs:
        sliced_mat = apply_oracle_valid_slice_matrix(mat, oracle_times, time_index, granularity="provision")
        r_slice = extract_top_k_rankings(sliced_mat, bench_data, corpus, top_k=100)
        oracle_valid_results[label] = evaluate_system(r_slice, bench_data)

    # Analytical Ablation & Hard Sub-Slices
    ablation_specs = [
        ("Hybrid-Lin (BGE-M3) [No Filter]", scores_lin_bge),
        ("Doc-Gated Hybrid (Predicted t_hat)", apply_date_gating_matrix(scores_lin_bge, pred_times, time_index, granularity="doc")),
        ("Prov-Gated Hybrid (Predicted t_hat)", apply_date_gating_matrix(scores_lin_bge, pred_times, time_index, granularity="provision")),
        ("Doc-Gated Hybrid (Oracle t*)", apply_date_gating_matrix(scores_lin_bge, oracle_times, time_index, granularity="doc")),
        ("Prov-Gated Hybrid (Oracle t*)", apply_date_gating_matrix(scores_lin_bge, oracle_times, time_index, granularity="provision")),
    ]
    event_subset = [s for s in bench_data if s.get("target_time_type") == "event_time"]
    query_subset = [s for s in bench_data if s.get("target_time_type") != "event_time"]
    amend_subset = [s for s in bench_data if s.get("amendment_sensitive")]
    cit_free_subset = [s for s in bench_data if s.get("leak_level") in ("strict_free", "no_docnum_no_art")]
    ablation_results = {}
    ablation_rows = []
    for label, mat in ablation_specs:
        r_all = extract_top_k_rankings(mat, bench_data, corpus, top_k=100)
        res_all = evaluate_system(r_all, bench_data)
        res_ev = evaluate_system({s["id"]: r_all[s["id"]] for s in event_subset}, event_subset)
        res_qt = evaluate_system({s["id"]: r_all[s["id"]] for s in query_subset}, query_subset)
        res_am = evaluate_system({s["id"]: r_all[s["id"]] for s in amend_subset}, amend_subset)
        res_cf = evaluate_system({s["id"]: r_all[s["id"]] for s in cit_free_subset}, cit_free_subset)
        ablation_results[label] = {
            "all": res_all,
            "event_time": res_ev,
            "query_time": res_qt,
            "amendment_sensitive": res_am,
            "citation_free": res_cf,
        }
        ablation_rows.append(
            f"| {label:<36} | {res_all['NDCG@10']:.4f} | {res_all['Success@10']:.4f} | {res_all['TVR@10']:.4f} "
            f"| {res_qt['NDCG@10']:.4f} | {res_ev['NDCG@10']:.4f} | {res_am['NDCG@10']:.4f} | {res_cf['NDCG@10']:.4f} |"
        )

    # Temporal Noise-Sensitivity Ablation (+/- 90d, 180d, 365d)
    pub_only_times = [str(s.get("published_at") or oracle_times[i])[:10] for i, s in enumerate(bench_data)]
    noise_regimes = [
        ("Always-QueryTime (pub)", pub_only_times),
        ("Independent (t_hat)", pred_times),
        ("Perturbed (+-90d)", build_perturbed_times(oracle_times, 90, seed=42)),
        ("Perturbed (+-180d)", build_perturbed_times(oracle_times, 180, seed=42)),
        ("Perturbed (+-365d)", build_perturbed_times(oracle_times, 365, seed=42)),
        ("Oracle (t*)", oracle_times),
    ]
    noise_robustness_results = {}
    noise_rows = []
    for reg_lbl, t_list in noise_regimes:
        m_gated = apply_date_gating_matrix(scores_lin_bge, t_list, time_index, granularity="provision")
        m_half = apply_halflife_decay_matrix(scores_lin_bge, t_list, time_index, half_life=1.5, granularity="provision")
        m_gauss = apply_gaussian_decay_matrix(scores_lin_bge, t_list, time_index, sigma=1.0, granularity="provision")
        r_g = evaluate_system(extract_top_k_rankings(m_gated, bench_data, corpus, top_k=100), bench_data)
        r_h = evaluate_system(extract_top_k_rankings(m_half, bench_data, corpus, top_k=100), bench_data)
        r_gs = evaluate_system(extract_top_k_rankings(m_gauss, bench_data, corpus, top_k=100), bench_data)
        noise_robustness_results[reg_lbl] = {
            "Prov-Gated Hybrid": r_g,
            "Prov-HalfLifeDecay (Hybrid)": r_h,
            "Prov-GaussDecay (Hybrid)": r_gs,
        }
        noise_rows.append(
            f"| {reg_lbl:<20} | {r_g['NDCG@10']:.4f} / {r_g['HD_NDCG@10']:.4f} / {r_g['TVR@10']:.4f} "
            f"| {r_h['NDCG@10']:.4f} / {r_h['HD_NDCG@10']:.4f} / {r_h['TVR@10']:.4f} "
            f"| {r_gs['NDCG@10']:.4f} / {r_gs['HD_NDCG@10']:.4f} / {r_gs['TVR@10']:.4f} |"
        )

    # Paired Significance Tests
    sig_pairs = [
        ("Prov-Gated Hybrid", "Hybrid-Lin (BGE-M3)"),
        ("Prov-Gated Hybrid", "Date-Gated Hybrid"),
        ("Prov-Gated Hybrid", "Prov-HalfLifeDecay (Hybrid)"),
        ("Prov-Gated Hybrid", "HalfLifeDecay (BGE-M3)"),
        ("Prov-HalfLifeDecay (Hybrid)", "Hybrid-Lin (BGE-M3)"),
        ("Date-Gated Hybrid", "Hybrid-Lin (BGE-M3)"),
    ]
    sig_results = []
    raw_pvals = []
    for cand_m, base_m in sig_pairs:
        if cand_m not in per_query_store or base_m not in per_query_store:
            continue
        for metric_k in ("NDCG@10", "Hit@10", "FirstCleanHit@10", "HD_NDCG@10", "nDCG_min@10", "TVR@10", "Success@10"):
            boot = paired_bootstrap_test(per_query_store[cand_m][metric_k], per_query_store[base_m][metric_k])
            wp = wilcoxon_signed_rank_p(per_query_store[cand_m][metric_k], per_query_store[base_m][metric_k])
            sig_results.append({
                "candidate": cand_m,
                "baseline": base_m,
                "metric": metric_k,
                "boot": boot,
                "wilcoxon_p": wp,
            })
            raw_pvals.append(boot["p_value"])
    adj_pvals = holm_bonferroni_adjust(raw_pvals)
    for rec, adj_p in zip(sig_results, adj_pvals):
        rec["holm_p"] = adj_p

    header = (
        "| Method                      | Input Group               | NDCG@10 | Hit@10 | FCH@10 | HD-NDCG | nDCG_min | Succ@10 | TVR@10 | wTVR@10 | TCR    | ms    |"
        "\n|:----------------------------|:--------------------------|:--------|:-------|:-------|:--------|:---------|:--------|:-------|:--------|:-------|:------|"
    )
    full_table = header + "\n" + "\n".join(table_rows)

    ab_header = (
        "| Setting (Hybrid-Lin BGE-M3)          | All nDCG | Succ@10 | All TVR | QT nDCG | ET nDCG | Amend nDCG | CitFree nDCG |"
        "\n|:-------------------------------------|:---------|:--------|:--------|:--------|:--------|:-----------|:-------------|"
    )
    ab_table = ab_header + "\n" + "\n".join(ablation_rows)

    noise_header = (
        "| Temporal Regime      | Prov-Gated (NDCG/HD/TVR) | Prov-HalfLife (NDCG/HD/TVR) | Prov-Gauss (NDCG/HD/TVR) |"
        "\n|:---------------------|:-------------------------|:----------------------------|:-------------------------|"
    )
    noise_table = noise_header + "\n" + "\n".join(noise_rows)

    payload = {
        "meta": {
            "num_queries": n_q,
            "num_query_time": len(query_subset),
            "num_event_time": len(event_subset),
            "num_amendment_sensitive": len(amend_subset),
            "num_citation_free": len(cit_free_subset),
            "corpus_size": n_c,
        },
        "stage1_temporal_eval": stage1_eval,
        "main_results": all_results,
        "oracle_valid_slice_results": oracle_valid_results,
        "ablation_results": ablation_results,
        "noise_robustness_results": noise_robustness_results,
        "significance_tests": sig_results,
    }
    with open(results_json, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    with open(summary_md, "w", encoding="utf-8") as f:
        f.write("# TARViLeg Retrieval Benchmark Results\n\n")
        f.write(
            f"Queries: **{n_q}** (`query_time`: {len(query_subset)}, `event_time`: {len(event_subset)}, "
            f"`amendment_sensitive`: {len(amend_subset)}, `citation_free`: {len(cit_free_subset)}) | "
            f"Shared Corpus Size: **{n_c}** provision chunks | Retrieval Depth: **K=100**\n\n"
        )
        f.write("## Main Retrieval Leaderboard (Using Independent Predicted Reference Date)\n\n")
        f.write(full_table + "\n\n")
        f.write("## Ablation & Slice Breakdown\n\n")
        f.write(ab_table + "\n\n")
        f.write("## Temporal Noise-Sensitivity Ablation\n\n")
        f.write(noise_table + "\n")

    print("\n" + "=" * 95)
    print(full_table)
    print("\n" + ab_table)
    print("\n" + noise_table)
    print("=" * 95 + "\n")


if __name__ == "__main__":
    run_benchmark()
