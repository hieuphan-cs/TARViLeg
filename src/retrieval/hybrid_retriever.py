"""
Naive Hybrid Retriever (Sparse BM25 + Dense Semantic Fusion via RRF).
Represents the de-facto modern industry standard for generic RAG systems (Time-Blind Baseline).
"""

import time
from collections import defaultdict
from typing import Dict, List, Optional, Tuple, Union

from src.indexing.bm25 import BM25Index
from src.retrieval.base import BaseRetriever
from src.retrieval.dense_retriever import DenseSemanticRetriever
from src.schemas.document import LegalChunk
from src.schemas.query import UserQuery
from src.schemas.response import RetrievalResult, RetrievedDocument


class HybridRRFRetriever(BaseRetriever):
    """
    Hybrid Retriever combining BM25 Sparse Search and Dense Semantic Search
    using Reciprocal Rank Fusion (RRF). Completely time-blind baseline.
    """

    def __init__(
        self,
        sparse_index: BM25Index,
        dense_retriever: DenseSemanticRetriever,
        documents: List[LegalChunk],
        rrf_k: int = 60
    ):
        self.sparse_index = sparse_index
        self.dense_retriever = dense_retriever
        self.documents = documents
        self.rrf_k = rrf_k

    def retrieve(self, query: Union[str, UserQuery], top_k: int = 5) -> RetrievalResult:
        start_time = time.perf_counter()
        query_text = query.text if isinstance(query, UserQuery) else query

        # 1. Sparse BM25 Ranking
        sparse_hits = self.sparse_index.search(query=query_text, top_k=len(self.documents))
        sparse_rank: Dict[int, int] = {doc_idx: rank for rank, (doc_idx, _) in enumerate(sparse_hits, start=1)}
        sparse_scores: Dict[int, float] = {doc_idx: score for doc_idx, score in sparse_hits}

        # 2. Dense Semantic Ranking
        dense_res = self.dense_retriever.retrieve(query=query_text, top_k=len(self.documents))
        dense_rank: Dict[int, int] = {}
        for rank, doc in enumerate(dense_res.documents, start=1):
            # match chunk_id back to doc index
            for idx, c in enumerate(self.documents):
                if c.chunk_id == doc.chunk_id:
                    dense_rank[idx] = rank
                    break

        # 3. Reciprocal Rank Fusion (RRF)
        all_doc_indices = set(sparse_rank.keys()).union(dense_rank.keys())
        rrf_scores: Dict[int, float] = defaultdict(float)

        for doc_idx in all_doc_indices:
            # Sparse RRF contribution
            if doc_idx in sparse_rank:
                rrf_scores[doc_idx] += 1.0 / (self.rrf_k + sparse_rank[doc_idx])
            # Dense RRF contribution
            if doc_idx in dense_rank:
                rrf_scores[doc_idx] += 1.0 / (self.rrf_k + dense_rank[doc_idx])

        # 4. Sort and take top_k
        ranked = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]

        retrieved_docs: List[RetrievedDocument] = []
        for doc_idx, score in ranked:
            chunk = self.documents[doc_idx]
            retrieved_docs.append(
                RetrievedDocument(
                    chunk_id=chunk.chunk_id,
                    node_type=chunk.node_type,
                    metadata=chunk.metadata,
                    text=chunk.text,
                    retrieval_text=chunk.retrieval_text,
                    score=float(score),
                    bm25_score=float(sparse_scores.get(doc_idx, 0.0)),
                    temporal_score=0.0,
                    temporal_validity_label="naive_hybrid_rrf"
                )
            )

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0

        return RetrievalResult(
            query=query_text,
            documents=retrieved_docs,
            total_candidates=len(self.documents),
            retrieval_time_ms=elapsed_ms
        )
