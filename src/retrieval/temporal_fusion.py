"""
Point-in-Time & Temporal Lineage-Aware Retrieval Engine (TARViLeg SOTA PIT-CD).
Implements continuous temporal kernel weighting, dense-sparse candidate fusion,
and bidirectional lineage graph traversal.
"""

import math
import re
import time
from datetime import date, datetime
from typing import Dict, List, Optional, Set, Tuple, Union

from src.indexing.bm25 import BM25Index
from src.retrieval.base import BaseRetriever
from src.retrieval.dense_retriever import DenseSemanticRetriever
from src.schemas.document import LegalChunk
from src.schemas.query import TemporalConstraint, TemporalIntent, UserQuery
from src.schemas.response import RetrievalResult, RetrievedDocument
from src.temporal.parser import TemporalQueryParser


class PointInTimeTemporalRetriever(BaseRetriever):
    """
    State-of-the-Art Time-Aware Legal Retriever.
    Combines:
    1. Hybrid candidate generation (Sparse BM25 + Dense Semantic vectors)
    2. Continuous mathematical validity kernel K(t_q, d)
    3. Multiplicative temporal gating (S_topical * sqrt(K))
    4. Bidirectional legal lineage graph traversal (replaces / superseded_by)
    """

    def __init__(
        self,
        index: BM25Index,
        documents: List[LegalChunk],
        dense_retriever: Optional[DenseSemanticRetriever] = None,
        temporal_parser: Optional[TemporalQueryParser] = None,
        decay_rate: float = 0.05,       # Decay penalty coefficient per year of expiration
        future_penalty: float = 0.01,   # Severe penalty for laws not yet in force at t
        alpha_sparse: float = 0.7,      # Topical weight for sparse lexical matching
        gating_exponent: float = 0.5,   # Exponent gamma for temporal kernel gating: Score = Topical * (K ^ gamma)
        enable_lineage_traversal: bool = True,  # Bidirectional graph traversal flag for ablation studies
        pool_size: int = 40
    ):
        self.index = index
        self.documents = documents
        self.dense_retriever = dense_retriever
        self.temporal_parser = temporal_parser or TemporalQueryParser()
        self.decay_rate = decay_rate
        self.future_penalty = future_penalty
        self.alpha_sparse = alpha_sparse
        self.gating_exponent = gating_exponent
        self.enable_lineage_traversal = enable_lineage_traversal
        self.pool_size = pool_size

        # O(1) Fast lookup maps for candidate indexing and lineage graph traversal
        self.chunk_map: Dict[str, LegalChunk] = {}
        self.chunk_id_to_idx: Dict[str, int] = {}
        for idx, chunk in enumerate(self.documents):
            if chunk.chunk_id is not None:
                cid_str = str(chunk.chunk_id)
                self.chunk_map[cid_str] = chunk
                self.chunk_id_to_idx[cid_str] = idx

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

    def compute_temporal_kernel(
        self,
        chunk: LegalChunk,
        target_date: date,
        intent: TemporalIntent,
        is_exact_date: bool = False,
        target_year: Optional[int] = None
    ) -> Tuple[float, str]:
        """
        Compute continuous mathematical temporal compatibility score K(t, d) in [0.0, 1.0].
        Accurately distinguishes between exact point dates and annual time spans.
        """
        if intent == TemporalIntent.COMPARISON:
            return 1.0, "comparison_active"

        v_from = self._parse_date(chunk.metadata.effect_date)
        v_to = self._parse_date(chunk.metadata.expire_date)

        # Fallback if no effect date
        if not v_from:
            status_name = (chunk.metadata.effect_status_name or "").lower()
            if "hết hiệu lực" in status_name:
                return 0.1, "expired_inferred"
            return 0.8, "unknown_validity"

        # Case 1: Exact Date Query (e.g. 20/07/2024 before an 01/08/2024 enactment)
        if is_exact_date:
            if target_date < v_from:
                years_premature = max(0.2, (v_from.year - target_date.year) + (v_from.month - target_date.month) / 12.0)
                kernel = max(self.future_penalty, math.exp(-1.5 * years_premature))
                return kernel, "future_law"
            if v_to and target_date >= v_to:
                years_expired = max(0.2, (target_date.year - v_to.year) + (target_date.month - v_to.month) / 12.0)
                kernel = max(0.01, math.exp(-self.decay_rate * years_expired))
                return kernel, "expired_law"
            return 1.0, "active_at_target"

        # Case 2: Year-Level Query (e.g. "năm 2024")
        q_year = target_year or target_date.year
        if q_year < v_from.year:
            years_premature = (v_from.year - q_year)
            kernel = max(self.future_penalty, math.exp(-0.8 * max(1, years_premature)))
            return kernel, "future_law"

        if v_to:
            # If law expired on Jan 1st of year Y, it was already expired throughout year Y
            if v_to.month == 1 and v_to.day == 1 and q_year >= v_to.year:
                years_expired = max(0.5, (q_year - v_to.year + 0.5))
                kernel = max(0.01, math.exp(-self.decay_rate * years_expired))
                return kernel, "expired_law"
            elif q_year > v_to.year:
                years_expired = max(1.0, (q_year - v_to.year))
                kernel = max(0.01, math.exp(-self.decay_rate * years_expired))
                return kernel, "expired_law"

        return 1.0, "active_at_target"

    def retrieve(
        self,
        query: Union[str, UserQuery],
        top_k: int = 5,
        reference_date: Optional[date] = None
    ) -> RetrievalResult:
        """
        Execute Point-in-Time Temporal Retrieval with Hybrid Generation & Lineage Traversal.
        """
        start_time = time.perf_counter()
        query_text = query.text if isinstance(query, UserQuery) else query

        # 1. Parse temporal constraint
        constraint = self.temporal_parser.parse(query_text)
        is_exact_date = constraint.target_date is not None and not constraint.is_relative and any(
            re.search(pat, query_text.lower()) for pat in [r"\bngày\s+\d", r"\d{1,2}[/-]\d{1,2}[/-]\d{4}", r"\d{4}-\d{1,2}-\d{1,2}"]
        )
        target_date = constraint.target_date
        if not target_date:
            if constraint.target_year:
                target_date = date(constraint.target_year, 6, 1)
            else:
                target_date = reference_date or date.today()

        # 2. Hybrid Candidate Scoring (BM25 + Dense Semantic)
        sparse_hits = self.index.search(query=query_text, top_k=self.pool_size)
        sparse_dict: Dict[int, float] = dict(sparse_hits)
        max_sparse = max(sparse_dict.values()) if sparse_dict else 1.0
        max_sparse = max(max_sparse, 1e-6)

        dense_dict: Dict[int, float] = {}
        if self.dense_retriever:
            dense_res = self.dense_retriever.retrieve(query=query_text, top_k=self.pool_size)
            for d in dense_res.documents:
                doc_idx = self.chunk_id_to_idx.get(str(d.chunk_id))
                if doc_idx is not None:
                    dense_dict[doc_idx] = d.score

        # Candidate pool
        candidate_indices = set(sparse_dict.keys()).union(dense_dict.keys())
        if not candidate_indices:
            return RetrievalResult(query=query_text, documents=[], total_candidates=0, retrieval_time_ms=0.0)

        scored_docs: List[RetrievedDocument] = []
        seen_chunk_ids: Set[str] = set()

        for doc_idx in candidate_indices:
            chunk = self.documents[doc_idx]
            cid = str(chunk.chunk_id or doc_idx)
            seen_chunk_ids.add(cid)

            # Normalized topical relevance (alpha * Sparse + (1 - alpha) * Dense)
            norm_sparse = sparse_dict.get(doc_idx, 0.0) / max_sparse
            dense_sim = dense_dict.get(doc_idx, 0.0)
            if self.dense_retriever:
                topical_score = self.alpha_sparse * norm_sparse + (1.0 - self.alpha_sparse) * max(0.0, dense_sim)
            else:
                topical_score = norm_sparse

            # Compute Temporal Validity Kernel
            k_score, status_label = self.compute_temporal_kernel(
                chunk=chunk,
                target_date=target_date,
                intent=constraint.intent,
                is_exact_date=is_exact_date,
                target_year=constraint.target_year
            )

            # Continuous Gating Formulation: Score = Topical * (K ^ gamma)
            final_score = topical_score * (k_score ** self.gating_exponent)

            scored_docs.append(
                RetrievedDocument(
                    chunk_id=chunk.chunk_id,
                    node_type=chunk.node_type,
                    metadata=chunk.metadata,
                    text=chunk.text,
                    retrieval_text=chunk.retrieval_text,
                    score=float(final_score),
                    bm25_score=float(sparse_dict.get(doc_idx, 0.0)),
                    temporal_score=float(k_score),
                    temporal_validity_label=status_label
                )
            )

        # 3. Bidirectional Lineage Traversal for Comparison & Transition Queries
        if self.enable_lineage_traversal and constraint.intent == TemporalIntent.COMPARISON:
            additional_chunks: List[RetrievedDocument] = []
            scored_docs.sort(key=lambda x: x.score, reverse=True)
            for doc in scored_docs[:3]:
                meta = doc.metadata
                # Check both forward (replaces) and backward (superseded_by)
                lineage_targets = [
                    meta.replaced_by,
                    getattr(meta, "replaces_chunk_id", None),
                    getattr(meta, "superseded_by_chunk_id", None)
                ]
                for target_id in lineage_targets:
                    if target_id and str(target_id) in self.chunk_map and str(target_id) not in seen_chunk_ids:
                        counterpart = self.chunk_map[str(target_id)]
                        seen_chunk_ids.add(str(target_id))
                        additional_chunks.append(
                            RetrievedDocument(
                                chunk_id=counterpart.chunk_id,
                                node_type=counterpart.node_type,
                                metadata=counterpart.metadata,
                                text=counterpart.text,
                                retrieval_text=counterpart.retrieval_text,
                                score=doc.score * 0.95,  # slight discount for traversed counterpart
                                bm25_score=doc.bm25_score,
                                temporal_score=1.0,
                                temporal_validity_label="lineage_counterpart"
                            )
                        )
            scored_docs.extend(additional_chunks)

        # 4. Rank and take top-k
        scored_docs.sort(key=lambda x: x.score, reverse=True)
        top_docs = scored_docs[:top_k]

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0

        return RetrievalResult(
            query=query_text,
            documents=top_docs,
            total_candidates=len(candidate_indices),
            retrieval_time_ms=elapsed_ms
        )
