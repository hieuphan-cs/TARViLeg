"""
Data models and schemas for TARViLeg.
"""

from src.schemas.document import (
    ChunkNodeType,
    LegalChunk,
    LegalDocument,
    LegalMetadata,
)
from src.schemas.evaluation import (
    BenchmarkReport,
    EvaluationQuery,
    QueryMetricResult,
)
from src.schemas.query import (
    ParsedQuery,
    TemporalConstraint,
    TemporalIntent,
    UserQuery,
)
from src.schemas.response import (
    Citation,
    GenerationResponse,
    LLMAnswer,
    RetrievalResult,
    RetrievedDocument,
)

__all__ = [
    "ChunkNodeType",
    "LegalMetadata",
    "LegalChunk",
    "LegalDocument",
    "TemporalIntent",
    "TemporalConstraint",
    "UserQuery",
    "ParsedQuery",
    "Citation",
    "RetrievedDocument",
    "RetrievalResult",
    "LLMAnswer",
    "EvaluationQuery",
    "QueryMetricResult",
    "BenchmarkReport",
]
