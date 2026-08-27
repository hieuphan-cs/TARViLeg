"""
Time-Aware Legal Retriever (TARViLeg Engine).
Integrates BM25 candidate retrieval with point-in-time legal validity filtering and temporal scoring.
"""

import time
from typing import List, Optional, Union

from src.core.config import settings
from src.indexing.bm25 import BM25Index
from src.retrieval.base import BaseRetriever
from src.schemas.document import LegalChunk
from src.schemas.query import ParsedQuery, TemporalConstraint, UserQuery
from src.schemas.response import RetrievalResult, RetrievedDocument
from src.temporal.parser import TemporalQueryParser
from src.temporal.scorer import TemporalScorer
from src.temporal.validity import LegalValidityChecker


class TemporalRetriever(BaseRetriever):
    """
    Time-Aware Legal Document Retriever.
    """

    def __init__(
        self,
        index: BM25Index,
        documents: List[LegalChunk],
        temporal_parser: Optional[TemporalQueryParser] = None,
        temporal_scorer: Optional[TemporalScorer] = None,
        candidate_pool_size: int = 30
    ):
        self.index = index
        self.documents = documents
        self.temporal_parser = temporal_parser or TemporalQueryParser()
        self.temporal_scorer = temporal_scorer or TemporalScorer()
        self.validity_checker = self.temporal_scorer.validity_checker
        self.candidate_pool_size = candidate_pool_size

    def retrieve(
        self,
        query: Union[str, UserQuery],
        top_k: int = 5,
        custom_constraint: Optional[TemporalConstraint] = None
    ) -> RetrievalResult:
        """
        Execute Time-Aware retrieval pipeline.
        """
        start_time = time.perf_counter()
        query_text = query.text if isinstance(query, UserQuery) else query

        # 1. Parse Temporal Constraints
        if custom_constraint:
            constraint = custom_constraint
        else:
            constraint = self.temporal_parser.parse(query_text)

        # 2. Candidate Retrieval (fetch a larger pool from BM25)
        pool_size = max(top_k * 3, self.candidate_pool_size)
        raw_candidates = self.index.search(query=query_text, top_k=pool_size)

        if not raw_candidates:
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            return RetrievalResult(
                query=query_text,
                documents=[],
                total_candidates=0,
                retrieval_time_ms=elapsed_ms
            )

        # 3. Score Normalization
        max_bm25 = max(score for _, score in raw_candidates) if raw_candidates else 1.0
        max_bm25 = max(max_bm25, 1e-6)

        scored_candidates: List[RetrievedDocument] = []

        # 4. Temporal Validity Evaluation & Re-scoring
        for doc_index, raw_bm25_score in raw_candidates:
            chunk = self.documents[doc_index]
            metadata = chunk.metadata

            # Normalized BM25 in range [0, 1]
            norm_bm25 = raw_bm25_score / max_bm25

            # Compute Temporal Alignment Score
            temporal_score = self.temporal_scorer.score_document(
                metadata=metadata,
                temporal_constraint=constraint
            )

            # Evaluate validity status label
            status = self.validity_checker.check_validity_at_point(
                metadata=metadata,
                target_date=constraint.target_date,
                target_year=constraint.target_year
            )

            # Blend scores
            final_score = self.temporal_scorer.blend_scores(
                normalized_bm25=norm_bm25,
                temporal_score=temporal_score
            )

            scored_candidates.append(
                RetrievedDocument(
                    chunk_id=chunk.chunk_id,
                    node_type=chunk.node_type,
                    metadata=metadata,
                    text=chunk.text,
                    retrieval_text=chunk.retrieval_text,
                    score=float(final_score),
                    bm25_score=float(raw_bm25_score),
                    temporal_score=float(temporal_score),
                    temporal_validity_label=status.value
                )
            )

        # 5. Sort by final blended score and take top_k
        scored_candidates.sort(key=lambda d: d.score, reverse=True)
        top_documents = scored_candidates[:top_k]

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0

        return RetrievalResult(
            query=query_text,
            documents=top_documents,
            total_candidates=len(raw_candidates),
            retrieval_time_ms=elapsed_ms
        )
