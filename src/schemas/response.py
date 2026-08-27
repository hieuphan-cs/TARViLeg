"""
Pydantic Schemas for Retrieval Results, Citations, and Generation Responses.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from src.schemas.document import LegalMetadata


class Citation(BaseModel):
    """
    Structured legal citation extracted or referenced in answers.
    """
    document_title: str
    doc_identity: Optional[str] = None
    article_number: Optional[str] = None
    clause_number: Optional[str] = None
    effect_date: Optional[str] = None
    effect_status_name: Optional[str] = None


class RetrievedDocument(BaseModel):
    """
    Single retrieved chunk enriched with retrieval & temporal scores.
    """
    chunk_id: Optional[Any] = None
    node_type: Optional[str] = "article"
    metadata: LegalMetadata = Field(default_factory=LegalMetadata)
    text: str
    retrieval_text: Optional[str] = None
    
    # Scoring Breakdown
    score: float = Field(..., description="Điểm xếp hạng tổng hợp cuối cùng")
    bm25_score: float = Field(default=0.0, description="Điểm BM25 gốc")
    temporal_score: float = Field(default=0.0, description="Điểm căn chỉnh thời gian")
    temporal_validity_label: Optional[str] = Field(default=None, description="Trạng thái hiệu lực tại thời điểm truy vấn")


class RetrievalResult(BaseModel):
    """
    Full output of the retrieval pipeline.
    """
    query: str
    documents: List[RetrievedDocument] = Field(default_factory=list)
    total_candidates: int = 0
    retrieval_time_ms: float = 0.0


class LLMAnswer(BaseModel):
    """
    Final generated response from the LLM generator.
    """
    query: str
    answer: str
    context: str
    retrieved_documents: List[RetrievedDocument] = Field(default_factory=list)
    citations: List[Citation] = Field(default_factory=list)
    model_name: str
    generation_time_ms: float = 0.0


# Backward-compatible / semantic alias
GenerationResponse = LLMAnswer
