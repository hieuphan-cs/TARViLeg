"""
Pydantic Schemas for Evaluation Datasets and Scientific Metrics.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class EvaluationQuery(BaseModel):
    """
    Gold-standard test sample for Information Retrieval evaluation.
    """
    query_id: str
    query_text: str
    target_year: Optional[int] = None
    target_date: Optional[str] = None
    relevant_chunk_ids: List[Any] = Field(default_factory=list, description="IDs của các chunk liên quan chính xác")
    relevant_doc_identities: Optional[List[str]] = Field(default=None, description="Số hiệu văn bản áp dụng đúng")
    gold_answer: Optional[str] = Field(default=None, description="Câu trả lời mẫu")


class QueryMetricResult(BaseModel):
    """
    Metrics computed for a single evaluation query.
    """
    query_id: str
    reciprocal_rank: float = 0.0
    ndcg_at_k: Dict[int, float] = Field(default_factory=dict)
    recall_at_k: Dict[int, float] = Field(default_factory=dict)
    precision_at_k: Dict[int, float] = Field(default_factory=dict)
    hit_at_k: Dict[int, bool] = Field(default_factory=dict)
    temporal_validity_accuracy: float = 0.0


class BenchmarkReport(BaseModel):
    """
    Aggregated benchmark summary across all evaluation queries.
    """
    total_queries: int
    mean_reciprocal_rank: float = 0.0  # MRR
    mrr_at_5: float = 0.0
    ndcg_at_5: float = 0.0
    recall_at_5: float = 0.0
    precision_at_5: float = 0.0
    hit_rate_at_5: float = 0.0
    mean_temporal_validity_acc: float = 0.0
    avg_retrieval_latency_ms: float = 0.0
    per_query_results: List[QueryMetricResult] = Field(default_factory=list)
