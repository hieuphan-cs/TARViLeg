"""
Information Retrieval (IR) and Temporal Evaluation Metrics.
"""

import math
from typing import Any, List, Set
from src.schemas.response import RetrievedDocument
from src.temporal.validity import LegalValidityChecker, ValidityStatus


def reciprocal_rank(retrieved_ids: List[Any], gold_ids: Set[Any]) -> float:
    """
    Calculate Reciprocal Rank (RR): 1 / rank of first relevant item.
    """
    for rank, doc_id in enumerate(retrieved_ids, start=1):
        if doc_id in gold_ids:
            return 1.0 / rank
    return 0.0


def recall_at_k(retrieved_ids: List[Any], gold_ids: Set[Any], k: int = 5) -> float:
    """
    Calculate Recall@k: Number of relevant items in top k / total gold relevant items.
    """
    if not gold_ids:
        return 1.0
    top_k_ids = set(retrieved_ids[:k])
    hits = len(top_k_ids.intersection(gold_ids))
    return hits / len(gold_ids)


def precision_at_k(retrieved_ids: List[Any], gold_ids: Set[Any], k: int = 5) -> float:
    """
    Calculate Precision@k: Number of relevant items in top k / k.
    """
    if k <= 0:
        return 0.0
    top_k_ids = set(retrieved_ids[:k])
    hits = len(top_k_ids.intersection(gold_ids))
    return hits / k


def hit_at_k(retrieved_ids: List[Any], gold_ids: Set[Any], k: int = 5) -> bool:
    """
    Check if at least one relevant document is in top k.
    """
    top_k_ids = set(retrieved_ids[:k])
    return len(top_k_ids.intersection(gold_ids)) > 0


def ndcg_at_k(retrieved_ids: List[Any], gold_ids: Set[Any], k: int = 5) -> float:
    """
    Calculate Normalized Discounted Cumulative Gain (NDCG@k) with binary relevance.
    """
    if not gold_ids:
        return 1.0

    dcg = 0.0
    for rank, doc_id in enumerate(retrieved_ids[:k], start=1):
        rel = 1.0 if doc_id in gold_ids else 0.0
        dcg += rel / math.log2(rank + 1)

    # Ideal DCG
    idcg = sum(1.0 / math.log2(i + 1) for i in range(1, min(len(gold_ids), k) + 1))
    if idcg == 0.0:
        return 0.0

    return dcg / idcg


def evaluate_temporal_validity_accuracy(
    retrieved_docs: List[RetrievedDocument],
    validity_checker: LegalValidityChecker,
    target_year: int = None,
    target_date = None,
    k: int = 5
) -> float:
    """
    Evaluate what percentage of retrieved documents in top k were actually valid at target time.
    """
    if not retrieved_docs or k <= 0:
        return 0.0

    top_docs = retrieved_docs[:k]
    valid_count = 0

    for doc in top_docs:
        status = validity_checker.check_validity_at_point(
            metadata=doc.metadata,
            target_date=target_date,
            target_year=target_year
        )
        if status in (ValidityStatus.ACTIVE_AT_TARGET, ValidityStatus.CURRENTLY_ACTIVE):
            valid_count += 1

    return valid_count / len(top_docs)
