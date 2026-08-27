"""
Evaluation package for TARViLeg.
"""

from src.evaluation.evaluator import LegalEvaluator
from src.evaluation.metrics import (
    evaluate_temporal_validity_accuracy,
    hit_at_k,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)

__all__ = [
    "reciprocal_rank",
    "recall_at_k",
    "precision_at_k",
    "hit_at_k",
    "ndcg_at_k",
    "evaluate_temporal_validity_accuracy",
    "LegalEvaluator",
]
