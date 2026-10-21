"""
Hard Boolean Metadata Filter Retriever (Traditional Database & Vector DB Metadata Filter Baseline).
Implements strict date filtering (valid_from <= target_date <= valid_to) combined with BM25.
"""

from datetime import date, datetime
import time
from typing import List, Optional, Union

from src.indexing.bm25 import BM25Index
from src.retrieval.base import BaseRetriever
from src.schemas.document import LegalChunk
from src.schemas.query import TemporalIntent, UserQuery
from src.schemas.response import RetrievalResult, RetrievedDocument
from src.temporal.parser import TemporalQueryParser


class HardBooleanFilterRetriever(BaseRetriever):
    """
    Standard Database / Vector DB approach: Strict Boolean Metadata Filtering.
    Discards any document not strictly active at target_date before scoring.
    """

    def __init__(
        self,
        index: BM25Index,
        documents: List[LegalChunk],
        temporal_parser: Optional[TemporalQueryParser] = None
    ):
        self.index = index
        self.documents = documents
        self.temporal_parser = temporal_parser or TemporalQueryParser()

    def _parse_date(self, date_val: Optional[str]) -> Optional[date]:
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

    def retrieve(self, query: Union[str, UserQuery], top_k: int = 5) -> RetrievalResult:
        start_time = time.perf_counter()
        query_text = query.text if isinstance(query, UserQuery) else query

        # Parse temporal constraint
        constraint = self.temporal_parser.parse(query_text)
        target_date = constraint.target_date
        if not target_date:
            if constraint.target_year:
                target_date = date(constraint.target_year, 7, 1)
            else:
                target_date = date.today()

        # Strict Boolean Filtering
        valid_doc_indices = set()
        for idx, chunk in enumerate(self.documents):
            v_from = self._parse_date(chunk.metadata.effect_date)
            v_to = self._parse_date(chunk.metadata.expire_date)

            if not v_from:
                continue

            # Strict check: must be active at target_date
            is_active = (target_date >= v_from) and (v_to is None or target_date < v_to)
            if is_active:
                valid_doc_indices.add(idx)

        # Candidate BM25 retrieval
        candidates = self.index.search(query=query_text, top_k=len(self.documents))

        # Filter strictly
        filtered_candidates = [
            (doc_idx, score) for doc_idx, score in candidates
            if doc_idx in valid_doc_indices
        ]

        top_candidates = filtered_candidates[:top_k]
        retrieved_docs: List[RetrievedDocument] = []
        for doc_idx, score in top_candidates:
            chunk = self.documents[doc_idx]
            retrieved_docs.append(
                RetrievedDocument(
                    chunk_id=chunk.chunk_id,
                    node_type=chunk.node_type,
                    metadata=chunk.metadata,
                    text=chunk.text,
                    retrieval_text=chunk.retrieval_text,
                    score=float(score),
                    bm25_score=float(score),
                    temporal_score=1.0,
                    temporal_validity_label="hard_filtered_valid"
                )
            )

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0

        return RetrievalResult(
            query=query_text,
            documents=retrieved_docs,
            total_candidates=len(filtered_candidates),
            retrieval_time_ms=elapsed_ms
        )
