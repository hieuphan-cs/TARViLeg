"""
Comprehensive Scientific Benchmark & Comparison Script for TARViLeg.
Compares 5 Modern Retrieval Methods on Temporal Legal Benchmarks:
1. Lexical Sparse BM25+
2. Dense Semantic Vector Retrieval
3. Naive Hybrid RRF (Sparse + Dense Fusion - Time-Blind)
4. Hard Boolean Metadata Filter (Strict Date Filter)
5. TARViLeg Proposed Method (PIT-CD: Point-in-Time Constraint Fusion & Lineage Traversal)
"""

import json
import math
from collections import defaultdict
from datetime import date, datetime
from typing import Any, Dict, List, Set

from rich.console import Console
from rich.table import Table

from src.indexing.bm25 import BM25Index
from src.ingestion.loader import LegalDocumentLoader
from src.retrieval.dense_retriever import DenseSemanticRetriever
from src.retrieval.hard_filter_retriever import HardBooleanFilterRetriever
from src.retrieval.hybrid_retriever import HybridRRFRetriever
from src.retrieval.sparse_retriever import SparseRetriever
from src.retrieval.temporal_fusion import PointInTimeTemporalRetriever
from src.schemas.document import LegalChunk

console = Console()


def parse_date(date_val: Any) -> Any:
    if not date_val or not isinstance(date_val, str):
        return None
    date_str = date_val.strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(date_str, fmt).date()
        except ValueError:
            continue
    if len(date_str) == 4 and date_str.isdigit():
        return date(int(date_str), 1, 1)
    return None


def calculate_metrics_for_retriever(
    name: str,
    retriever: Any,
    queries: List[Dict[str, Any]],
    documents: List[LegalChunk],
    k: int = 3
) -> Dict[str, float]:
    doc_map = {str(c.chunk_id): c for c in documents}

    rr_list = []
    recall_list = []
    ndcg_list = []
    hit_list = []
    temp_acc_list = []

    hnr_success = 0
    hnr_total = 0

    for q in queries:
        q_text = q["query_text"]
        gold_ids = set(q["ground_truth"]["perfect_matches"])
        hard_negs = set(q["ground_truth"].get("temporal_hard_negatives", []))
        t_ctx = q.get("temporal_context", {})
        target_d = parse_date(t_ctx.get("target_date"))
        intent = t_ctx.get("intent", "unspecified")

        # Run retrieval
        res = retriever.retrieve(query=q_text, top_k=k)
        retrieved_ids = [str(d.chunk_id) for d in res.documents]

        # 1. Reciprocal Rank (RR)
        rr = 0.0
        for rank, cid in enumerate(retrieved_ids, start=1):
            if cid in gold_ids:
                rr = 1.0 / rank
                break
        rr_list.append(rr)

        # 2. Recall@k
        hits = len(set(retrieved_ids[:k]).intersection(gold_ids))
        recall = hits / len(gold_ids) if gold_ids else 1.0
        recall_list.append(recall)

        # 3. Hit Rate@k
        hit_list.append(1.0 if hits > 0 else 0.0)

        # 4. NDCG@k
        dcg = 0.0
        for rank, cid in enumerate(retrieved_ids[:k], start=1):
            rel = 1.0 if cid in gold_ids else 0.0
            dcg += rel / math.log2(rank + 1)
        idcg = sum(1.0 / math.log2(i + 1) for i in range(1, min(len(gold_ids), k) + 1))
        ndcg_list.append(dcg / idcg if idcg > 0 else 0.0)

        # 5. Temporal Validity Accuracy@k
        if target_d and intent != "comparison":
            valid_count = 0
            for cid in retrieved_ids[:k]:
                chunk = doc_map.get(cid)
                if chunk:
                    v_from = parse_date(chunk.metadata.effect_date)
                    v_to = parse_date(chunk.metadata.expire_date)
                    if v_from and (target_d >= v_from) and (v_to is None or target_d < v_to):
                        valid_count += 1
            temp_acc_list.append(valid_count / len(retrieved_ids[:k]) if retrieved_ids[:k] else 0.0)
        else:
            temp_acc_list.append(1.0)

        # 6. Hard Negative Resistance@1
        if hard_negs:
            hnr_total += 1
            top_1 = retrieved_ids[0] if retrieved_ids else None
            # Success if Top-1 is NOT a hard negative and is in gold_ids
            if top_1 and top_1 not in hard_negs and top_1 in gold_ids:
                hnr_success += 1

    return {
        "mrr": sum(rr_list) / len(rr_list),
        "recall": sum(recall_list) / len(recall_list),
        "ndcg": sum(ndcg_list) / len(ndcg_list),
        "hit_rate": sum(hit_list) / len(hit_list),
        "temp_acc": sum(temp_acc_list) / len(temp_acc_list),
        "hnr_1": (hnr_success / hnr_total) if hnr_total > 0 else 1.0,
    }


def run_benchmark_suite(
    corpus_path: str = "data/sample/sample_law.json",
    benchmark_path: str = "data/sample/benchmark_queries_v2.json",
    top_k: int = 10
):
    console.print("\n[bold cyan]====================================================================[/bold cyan]")
    console.print("[bold yellow]       TARViLeg: THỬ NGHIỆM ĐỐI CHIẾU 5 PHƯƠNG PHÁP RETRIEVAL       [/bold yellow]")
    console.print("[bold cyan]====================================================================[/bold cyan]\n")

    # 1. Load Data & Index
    loader = LegalDocumentLoader()
    docs = loader.load_json(corpus_path)
    sparse_index = BM25Index()
    sparse_index.load("storage/bm25_index", "legal_bm25.index")

    with open(benchmark_path, "r", encoding="utf-8") as f:
        queries = json.load(f)

    console.print(f"Tổng số văn bản trong Corpus: [bold green]{len(docs)}[/bold green] chunks")
    console.print(f"Tổng số câu hỏi kiểm thử (Benchmark V2): [bold green]{len(queries)}[/bold green] queries (5 categories)")
    console.print(f"Top-K đánh giá: [bold green]K = {top_k}[/bold green]\n")

    # 2. Initialize 5 Retrievers
    dense_retriever = DenseSemanticRetriever(documents=docs)
    sparse_retriever = SparseRetriever(index=sparse_index, documents=docs)
    hybrid_retriever = HybridRRFRetriever(sparse_index=sparse_index, dense_retriever=dense_retriever, documents=docs)
    hard_filter_retriever = HardBooleanFilterRetriever(index=sparse_index, documents=docs)
    tarvileg_retriever = PointInTimeTemporalRetriever(
        index=sparse_index,
        documents=docs,
        dense_retriever=dense_retriever
    )

    models = [
        ("1. Sparse BM25+ (Lexical Only)", sparse_retriever),
        ("2. Dense Semantic (Vector Only)", dense_retriever),
        ("3. Naive Hybrid RRF (Sparse + Dense)", hybrid_retriever),
        ("4. Hard Boolean Metadata Filter", hard_filter_retriever),
        ("5. TARViLeg (PIT-CD + Lineage Traversal) [Ours]", tarvileg_retriever),
    ]

    results = {}
    for name, ret in models:
        metrics = calculate_metrics_for_retriever(name, ret, queries, docs, k=top_k)
        results[name] = metrics

    # 3. Render Rich Summary Table
    table = Table(
        title="BẢNG SO SÁNH HIỆU NĂNG CÁC PHƯƠNG PHÁP RETRIEVAL (BENCHMARK 20 CÂU HỎI)",
        show_header=True,
        header_style="bold magenta"
    )
    table.add_column("Phương Pháp Retrieval", style="cyan", width=36)
    table.add_column("MRR@3", justify="right", width=10)
    table.add_column("NDCG@3", justify="right", width=10)
    table.add_column("Recall@3", justify="right", width=10)
    table.add_column("Hit Rate@3", justify="right", width=12)
    table.add_column("T-Acc@3", justify="right", style="yellow", width=10)
    table.add_column("HNR@1", justify="right", style="bold green", width=10)

    for name, m in results.items():
        is_ours = "[Ours]" in name
        row_style = "bold green" if is_ours else None
        table.add_row(
            name,
            f"{m['mrr']:.4f}",
            f"{m['ndcg']:.4f}",
            f"{m['recall']:.4f}",
            f"{m['hit_rate']*100:.1f}%",
            f"{m['temp_acc']*100:.1f}%",
            f"{m['hnr_1']*100:.1f}%",
            style=row_style
        )

    console.print(table)

    print("\nPLAIN METRICS TABLE:")
    print("Method | MRR@3 | NDCG@3 | Recall@3 | Hit@3 | T-Acc@3 | HNR@1")
    for name, m in results.items():
        print(f"{name} | {m['mrr']:.4f} | {m['ndcg']:.4f} | {m['recall']:.4f} | {m['hit_rate']*100:.1f}% | {m['temp_acc']*100:.1f}% | {m['hnr_1']*100:.1f}%")

    console.print("\n[dim]Ghi chú các chỉ số khoa học:[/dim]")
    console.print("[dim]- T-Acc@3 (Temporal Validity Accuracy): Tỷ lệ điều luật trong Top-3 thực sự có hiệu lực tại mốc thời gian tra cứu.[/dim]")
    console.print("[dim]- HNR@1 (Hard Negative Resistance): Tỷ lệ đưa đúng phiên bản luật vào Rank #1, không bị đánh lừa bởi điều luật cùng tên khác thời kỳ.[/dim]\n")


if __name__ == "__main__":
    run_benchmark_suite()
