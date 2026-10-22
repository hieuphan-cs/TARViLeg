from __future__ import annotations

import json
import math
import sys
from datetime import date
from pathlib import Path
from typing import Dict, List, Any, Optional

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from retrieval.corpus_loader import ChunkRecord, parse_date
from retrieval.sparse import BM25Retriever
from retrieval.dense import DenseSemanticRetriever
from retrieval.hard_filter import HardBooleanFilterRetriever
from retrieval.tarvileg import TARViLegRetriever


def is_temporally_valid(rec: ChunkRecord, t_date: Optional[date]) -> bool:
    if t_date is None:
        return True
    eff = rec.effect_date
    exp = rec.expire_date
    return (eff is None or t_date >= eff) and (exp is None or t_date < exp)


def dict_to_chunk_record(d: Dict[str, Any]) -> ChunkRecord:
    return ChunkRecord(
        chunk_id=d["chunk_id"],
        document_id="",
        doc_identity=d.get("doc_identity", ""),
        document_title=d.get("document_title", ""),
        effect_date=parse_date(d.get("effect_date")),
        expire_date=parse_date(d.get("expire_date")),
        effect_status=d.get("effect_status", ""),
        hierarchy_path=[],
        text=d.get("text", ""),
    )


def evaluate_retrievers(
    test_set_path: str = "data/test_set/benchmark_test_set.json",
    top_k_list: List[int] = [1, 3, 5],
):
    path = Path(test_set_path)
    if not path.is_absolute():
        path = ROOT / path

    print(f"Loading test set from: {path}")
    with open(path, "r", encoding="utf-8") as f:
        test_set = json.load(f)

    print(f"Total test queries: {len(test_set)}")

    bm25 = BM25Retriever()
    dense = DenseSemanticRetriever()
    hard_filter = HardBooleanFilterRetriever(base_retriever=dense)
    tarvileg = TARViLegRetriever(semantic_retriever=dense, alpha=0.55)

    methods = {
        "BM25 Lexical (Time-Blind)": lambda q, t, pool: bm25.retrieve(q, top_k=max(top_k_list), candidate_pool=pool),
        "Dense Semantic (Time-Blind)": lambda q, t, pool: dense.retrieve(q, top_k=max(top_k_list), candidate_pool=pool),
        "Hard Boolean Filter (Strict Date)": lambda q, t, pool: hard_filter.retrieve(q, target_time=t, top_k=max(top_k_list), candidate_pool=pool),
        "TARViLeg Proposed (Semantic + Time Rerank)": lambda q, t, pool: tarvileg.retrieve(q, target_time=t, top_k=max(top_k_list), candidate_pool=pool),
    }

    metrics_results = {m: {} for m in methods}

    for method_name, retrieve_fn in methods.items():
        time_aware_hit_1 = []
        time_aware_hit_3 = []
        time_aware_recall_3 = []
        mrr_list = []
        ndcg_list = []
        temporal_validity_list = []

        for item in test_set:
            q_text = item["query"]
            t_val = item["time"]
            gold_ids = set(item["true"])
            candidate_pool = [dict_to_chunk_record(c) for c in item["candidates"]]
            t_date = parse_date(t_val)

            results = retrieve_fn(q_text, t_val, candidate_pool)

            # Strict Time-Aware Hit: Chunk must be in gold_ids AND temporally valid at query time
            valid_1 = [rec.chunk_id for rec, _ in results[:1] if rec.chunk_id in gold_ids and is_temporally_valid(rec, t_date)]
            valid_3 = [rec.chunk_id for rec, _ in results[:3] if rec.chunk_id in gold_ids and is_temporally_valid(rec, t_date)]

            time_aware_hit_1.append(1.0 if valid_1 else 0.0)
            time_aware_hit_3.append(1.0 if valid_3 else 0.0)

            # Recall@3: valid hits / gold_ids
            time_aware_recall_3.append(len(valid_3) / len(gold_ids) if gold_ids else 1.0)

            # MRR@5: Rank of first chunk that is in gold_ids AND temporally valid
            rr = 0.0
            for rank, (rec, _) in enumerate(results[:5], start=1):
                if rec.chunk_id in gold_ids and is_temporally_valid(rec, t_date):
                    rr = 1.0 / rank
                    break
            mrr_list.append(rr)

            # NDCG@5
            dcg = 0.0
            for rank, (rec, _) in enumerate(results[:5], start=1):
                rel = 1.0 if (rec.chunk_id in gold_ids and is_temporally_valid(rec, t_date)) else 0.0
                dcg += rel / math.log2(rank + 1)
            idcg = sum(1.0 / math.log2(i + 1) for i in range(1, min(len(gold_ids), 5) + 1))
            ndcg_list.append(dcg / idcg if idcg > 0 else 0.0)

            # Temporal validity of top 3
            top_3 = results[:3]
            v_cnt = sum(1 for rec, _ in top_3 if is_temporally_valid(rec, t_date))
            temporal_validity_list.append(v_cnt / len(top_3) if top_3 else 1.0)

        metrics_results[method_name] = {
            "Hit@1": sum(time_aware_hit_1) / len(time_aware_hit_1) * 100,
            "Hit@3": sum(time_aware_hit_3) / len(time_aware_hit_3) * 100,
            "Recall@3": sum(time_aware_recall_3) / len(time_aware_recall_3) * 100,
            "MRR@5": sum(mrr_list) / len(mrr_list) * 100,
            "NDCG@5": sum(ndcg_list) / len(ndcg_list) * 100,
            "Temp_Validity@3": sum(temporal_validity_list) / len(temporal_validity_list) * 100,
        }

    print("\n" + "=" * 105)
    print("      KẾT QUẢ BENCHMARK TRUY HỒI ĐỐI CHIẾU: ĐÒI HỎI ĐÚNG CHUNK LUẬT VÀ ĐÚNG HIỆU LỰC THỜI GIAN")
    print("=" * 105)
    header = f"{'Phương Pháp (Method)':<42} | {'Hit@1':<8} | {'Hit@3':<8} | {'Recall@3':<10} | {'MRR@5':<8} | {'NDCG@5':<8} | {'Temp_Valid@3':<12}"
    print(header)
    print("-" * 105)

    for method, scores in metrics_results.items():
        row = (
            f"{method:<42} | "
            f"{scores['Hit@1']:>7.2f}% | "
            f"{scores['Hit@3']:>7.2f}% | "
            f"{scores['Recall@3']:>9.2f}% | "
            f"{scores['MRR@5']:>7.2f}% | "
            f"{scores['NDCG@5']:>7.2f}% | "
            f"{scores['Temp_Validity@3']:>11.2f}%"
        )
        print(row)
    print("=" * 105)

    res_path = ROOT / "data" / "test_set" / "benchmark_results.json"
    with open(res_path, "w", encoding="utf-8") as f:
        json.dump(metrics_results, f, ensure_ascii=False, indent=2)
    print(f"Đã lưu kết quả chi tiết tại: {res_path}")


if __name__ == "__main__":
    evaluate_retrievers()
