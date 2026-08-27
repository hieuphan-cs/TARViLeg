"""
Sparse BM25 Retriever Implementation.
"""

import time
from typing import List, Union
from src.indexing.bm25 import BM25Index
from src.retrieval.base import BaseRetriever
from src.schemas.document import LegalChunk
from src.schemas.query import UserQuery
from src.schemas.response import RetrievalResult, RetrievedDocument


class SparseRetriever(BaseRetriever):
    """
    Standard Sparse BM25 / BM25+ Retriever.
    """

    def __init__(self, index: BM25Index, documents: List[LegalChunk]):
        self.index = index
        self.documents = documents

    def retrieve(self, query: Union[str, UserQuery], top_k: int = 5) -> RetrievalResult:
        """
        Perform standard lexical retrieval without temporal re-ranking.
        """
        start_time = time.perf_counter()
        query_text = query.text if isinstance(query, UserQuery) else query

        raw_results = self.index.search(query=query_text, top_k=top_k)

        retrieved_docs: List[RetrievedDocument] = []
        for doc_index, score in raw_results:
            chunk = self.documents[doc_index]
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
                    temporal_validity_label="unfiltered"
                )
            )

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0

        return RetrievalResult(
            query=query_text,
            documents=retrieved_docs,
            total_candidates=len(raw_results),
            retrieval_time_ms=elapsed_ms
        )
