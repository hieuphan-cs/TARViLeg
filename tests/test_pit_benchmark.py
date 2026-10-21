"""
Test PIT Temporal Retriever against Benchmark V2.
"""

import json
from src.indexing.bm25 import BM25Index
from src.ingestion.loader import LegalDocumentLoader
from src.retrieval.temporal_fusion import PointInTimeTemporalRetriever


def run_test():
    loader = LegalDocumentLoader()
    docs = loader.load_json("data/sample/sample_law.json")
    index = BM25Index()
    index.load("storage/bm25_index", "legal_bm25.index")

    retriever = PointInTimeTemporalRetriever(index=index, documents=docs)

    with open("data/sample/benchmark_queries_v2.json", "r", encoding="utf-8") as f:
        queries = json.load(f)

    print(f"=== EVALUATION ON BENCHMARK V2 ({len(queries)} QUERIES) ===")
    hits = 0
    hard_neg_avoided = 0
    total_hard_neg_cases = 0

    for q in queries:
        qid = q["query_id"]
        category = q["category"]
        text = q["query_text"]
        g_truth = set(q["ground_truth"]["perfect_matches"])
        hard_negs = set(q["ground_truth"].get("temporal_hard_negatives", []))

        res = retriever.retrieve(query=text, top_k=2)
        top_ids = [d.chunk_id for d in res.documents]
        top_1 = top_ids[0] if top_ids else None

        is_hit = bool(set(top_ids).intersection(g_truth))
        if is_hit:
            hits += 1

        if hard_negs:
            total_hard_neg_cases += 1
            if top_1 not in hard_negs:
                hard_neg_avoided += 1

        print(f"[{category}] {qid}")
        print(f"   Query: {text}")
        print(f"   Top-2 Retrieved: {top_ids} | Gold: {list(g_truth)}")
        print(f"   Scores: {[round(d.score, 4) for d in res.documents]}")
        print(f"   Hit@2: {is_hit}")

    print("\n=== SUMMARY METRICS ===")
    print(f"Hit Rate@2: {hits / len(queries) * 100:.1f}% ({hits}/{len(queries)})")
    if total_hard_neg_cases > 0:
        print(f"Hard Negative Resistance@1: {hard_neg_avoided / total_hard_neg_cases * 100:.1f}% ({hard_neg_avoided}/{total_hard_neg_cases})")


if __name__ == "__main__":
    run_test()
