"""
Automated Evaluation Runner and Benchmarking Engine for TARViLeg.
"""

import json
from pathlib import Path
from typing import List, Union

from src.core.logger import logger
from src.evaluation.metrics import (
    evaluate_temporal_validity_accuracy,
    hit_at_k,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)
from src.retrieval.base import BaseRetriever
from src.schemas.evaluation import BenchmarkReport, EvaluationQuery, QueryMetricResult
from src.temporal.validity import LegalValidityChecker


class LegalEvaluator:
    """
    Evaluator runner for measuring IR accuracy on benchmark sets.
    """

    def __init__(self, retriever: BaseRetriever, validity_checker: LegalValidityChecker = None):
        self.retriever = retriever
        self.validity_checker = validity_checker or LegalValidityChecker()

    def evaluate_queries(
        self,
        eval_queries: List[EvaluationQuery],
        k: int = 5
    ) -> BenchmarkReport:
        """
        Evaluate a batch of evaluation queries and return a comprehensive BenchmarkReport.
        """
        logger.info(f"Running benchmark evaluation on [cyan]{len(eval_queries)}[/cyan] queries (k={k})...")
        
        per_query_results: List[QueryMetricResult] = []
        total_time_ms = 0.0

        for query_item in eval_queries:
            gold_ids = set(query_item.relevant_chunk_ids)

            # Perform retrieval
            res = self.retriever.retrieve(query=query_item.query_text, top_k=k)
            total_time_ms += res.retrieval_time_ms

            retrieved_chunk_ids = [doc.chunk_id for doc in res.documents]

            # Calculate individual metrics
            rr = reciprocal_rank(retrieved_chunk_ids, gold_ids)
            r_at_k = recall_at_k(retrieved_chunk_ids, gold_ids, k=k)
            p_at_k = precision_at_k(retrieved_chunk_ids, gold_ids, k=k)
            h_at_k = hit_at_k(retrieved_chunk_ids, gold_ids, k=k)
            n_at_k = ndcg_at_k(retrieved_chunk_ids, gold_ids, k=k)

            # Temporal validity check
            temp_acc = evaluate_temporal_validity_accuracy(
                retrieved_docs=res.documents,
                validity_checker=self.validity_checker,
                target_year=query_item.target_year,
                target_date=self.validity_checker.parse_legal_date(query_item.target_date),
                k=k
            )

            per_query_results.append(
                QueryMetricResult(
                    query_id=query_item.query_id,
                    reciprocal_rank=rr,
                    ndcg_at_k={k: n_at_k},
                    recall_at_k={k: r_at_k},
                    precision_at_k={k: p_at_k},
                    hit_at_k={k: h_at_k},
                    temporal_validity_accuracy=temp_acc
                )
            )

        n = max(len(eval_queries), 1)
        mean_mrr = sum(r.reciprocal_rank for r in per_query_results) / n
        mean_ndcg = sum(r.ndcg_at_k[k] for r in per_query_results) / n
        mean_recall = sum(r.recall_at_k[k] for r in per_query_results) / n
        mean_precision = sum(r.precision_at_k[k] for r in per_query_results) / n
        mean_hit = sum(1.0 if r.hit_at_k[k] else 0.0 for r in per_query_results) / n
        mean_temp_acc = sum(r.temporal_validity_accuracy for r in per_query_results) / n
        avg_latency = total_time_ms / n

        report = BenchmarkReport(
            total_queries=len(eval_queries),
            mean_reciprocal_rank=mean_mrr,
            mrr_at_5=mean_mrr,
            ndcg_at_5=mean_ndcg,
            recall_at_5=mean_recall,
            precision_at_5=mean_precision,
            hit_rate_at_5=mean_hit,
            mean_temporal_validity_acc=mean_temp_acc,
            avg_retrieval_latency_ms=avg_latency,
            per_query_results=per_query_results
        )

        return report

    @staticmethod
    def load_benchmark_dataset(file_path: Union[str, Path]) -> List[EvaluationQuery]:
        """
        Load evaluation queries from a JSON file.
        """
        path = Path(file_path)
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        queries = []
        for item in data:
            queries.append(EvaluationQuery(**item))
        return queries
