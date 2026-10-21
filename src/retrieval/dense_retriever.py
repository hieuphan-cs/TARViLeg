"""
Dense Semantic Vector Retriever for Vietnamese Legal Corpora.
Wraps DenseVectorIndex implementing BaseRetriever with cosine-similarity ranking.
"""

import time
from typing import List, Optional, Tuple, Union

from src.indexing.dense_index import DenseVectorIndex
from src.ingestion.tokenizer import VietnameseLegalTokenizer, default_tokenizer
from src.retrieval.base import BaseRetriever
from src.schemas.document import LegalChunk
from src.schemas.query import UserQuery
from src.schemas.response import RetrievalResult, RetrievedDocument


class DenseSemanticRetriever(BaseRetriever):
    """
    Dense Semantic Retriever representing queries and documents as normalized
    dense vectors in a semantic feature space with cosine-similarity ranking.
    """

    def __init__(
        self,
        documents: List[LegalChunk],
        index: Optional[DenseVectorIndex] = None,
        tokenizer: Optional[VietnameseLegalTokenizer] = None,
        dim: int = 384
    ):
        self.documents = documents
        self.index = index or DenseVectorIndex(dim=dim)
        if not self.index.is_built:
            self.index.build(documents)

    def retrieve(self, query: Union[str, UserQuery], top_k: int = 5) -> RetrievalResult:
        """Retrieve top_k documents by dense semantic similarity."""
        start_time = time.perf_counter()
        query_text = query.text if isinstance(query, UserQuery) else query

        hits = self.index.search(query=query_text, top_k=top_k)

        retrieved_docs: List[RetrievedDocument] = []
        for doc_idx, sim in hits:
            chunk = self.documents[doc_idx]
            retrieved_docs.append(
                RetrievedDocument(
                    chunk_id=chunk.chunk_id,
                    node_type=chunk.node_type,
                    metadata=chunk.metadata,
                    text=chunk.text,
                    retrieval_text=chunk.retrieval_text,
                    score=float(sim),
                    bm25_score=0.0,
                    temporal_score=0.0,
                    temporal_validity_label="dense_semantic"
                )
            )

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0

        return RetrievalResult(
            query=query_text,
            documents=retrieved_docs,
            total_candidates=len(self.documents),
            retrieval_time_ms=elapsed_ms
        )
