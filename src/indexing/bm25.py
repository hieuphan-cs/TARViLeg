"""
Sparse Lexical Indexing Module powered by rank-bm25.
Utilizes the standard rank_bm25 library (BM25Plus / BM25Okapi) with Vietnamese Legal Tokenization.
"""

import pickle
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
from rank_bm25 import BM25Okapi, BM25Plus

from src.core.exceptions import IndexingError, IndexNotFoundError
from src.core.logger import logger
from src.indexing.base import BaseIndex
from src.ingestion.tokenizer import VietnameseLegalTokenizer, default_tokenizer
from src.schemas.document import LegalChunk


class BM25Index(BaseIndex):
    """
    Standard BM25+ / Okapi BM25 Index powered by rank-bm25 library.
    Provides fast, vectorized lexical retrieval with persistence support.
    """

    def __init__(
        self,
        k1: float = 1.5,
        b: float = 0.75,
        delta: float = 0.25,
        algorithm: str = "bm25+",
        tokenizer: Optional[VietnameseLegalTokenizer] = None
    ):
        self.k1 = k1
        self.b = b
        self.delta = delta
        self.algorithm = algorithm.lower()
        self.tokenizer = tokenizer or default_tokenizer

        # Model & State
        self.model: Optional[Union[BM25Plus, BM25Okapi]] = None
        self.num_documents: int = 0
        self.doc_ids: List[Union[str, int]] = []
        self.is_built: bool = False

    @property
    def avg_doc_length(self) -> float:
        return float(self.model.avgdl) if self.model else 0.0

    @property
    def doc_lengths(self) -> List[int]:
        return list(self.model.doc_len) if self.model else []

    @property
    def idf(self) -> Dict[str, float]:
        return dict(self.model.idf) if self.model else {}

    @property
    def postings(self) -> Dict[str, Any]:
        """Vocabulary representation compatible with legacy code and monitoring."""
        if self.model and hasattr(self.model, "idf"):
            return self.model.idf
        return {}

    def build(self, documents: List[LegalChunk]) -> None:
        """Build BM25 index using rank_bm25 library."""
        logger.info(f"Building BM25 Index ({self.algorithm}) using rank_bm25 for {len(documents):,} documents...")
        self.num_documents = len(documents)
        self.doc_ids = []
        corpus_tokens: List[List[str]] = []

        for doc_index, chunk in enumerate(documents):
            text_to_index = chunk.retrieval_text or chunk.text
            tokens = self.tokenizer.tokenize(text_to_index)
            corpus_tokens.append(tokens)
            self.doc_ids.append(chunk.chunk_id if chunk.chunk_id is not None else doc_index)

        if self.algorithm == "bm25+":
            self.model = BM25Plus(corpus_tokens, k1=self.k1, b=self.b, delta=self.delta)
        else:
            self.model = BM25Okapi(corpus_tokens, k1=self.k1, b=self.b)

        self.is_built = True
        logger.info(
            f"BM25 Index ready. Vocabulary size: {len(self.model.idf):,} terms, "
            f"Avg doc length: {self.avg_doc_length:.1f} tokens."
        )

    def search(self, query: str, top_k: int = 5) -> List[Tuple[int, float]]:
        """Search top_k documents by BM25 score."""
        if not self.is_built or self.model is None:
            raise IndexingError("BM25 Index has not been built or loaded yet.")

        tokens = self.tokenizer.tokenize(query)
        if not tokens or self.num_documents == 0:
            return []

        scores = self.model.get_scores(tokens)
        top_k = min(top_k, self.num_documents)
        
        # Use numpy argsort for fast vector ranking
        top_indices = np.argsort(scores)[::-1][:top_k]
        
        results: List[Tuple[int, float]] = []
        for idx in top_indices:
            score = float(scores[idx])
            if score > 0.0:
                results.append((int(idx), score))
        return results

    def save(self, output_dir: Union[str, Path], filename: str = "bm25_index.pkl") -> Path:
        """Persist BM25 model to disk."""
        if not self.is_built or self.model is None:
            raise IndexingError("Cannot save an unbuilt index.")

        out_path = Path(output_dir)
        out_path.mkdir(parents=True, exist_ok=True)
        file_target = out_path / filename

        state = {
            "model": self.model,
            "k1": self.k1,
            "b": self.b,
            "delta": self.delta,
            "algorithm": self.algorithm,
            "num_documents": self.num_documents,
            "doc_ids": self.doc_ids,
        }

        with open(file_target, "wb") as f:
            pickle.dump(state, f, protocol=pickle.HIGHEST_PROTOCOL)

        logger.info(f"Persisted BM25 Index to {file_target.resolve()}")
        return file_target

    def load(self, input_dir: Union[str, Path], filename: str = "bm25_index.pkl") -> None:
        """Load persisted BM25 model from disk."""
        in_path = Path(input_dir) / filename
        if not in_path.exists():
            raise IndexNotFoundError(f"BM25 index file not found at: {in_path.resolve()}")

        logger.info(f"Loading BM25 Index from: {in_path.resolve()}")
        with open(in_path, "rb") as f:
            state = pickle.load(f)

        self.k1 = state.get("k1", 1.5)
        self.b = state.get("b", 0.75)
        self.delta = state.get("delta", 0.25)
        self.algorithm = state.get("algorithm", "bm25+")
        self.num_documents = state.get("num_documents", 0)
        self.doc_ids = state.get("doc_ids", [])
        
        if "model" in state and state["model"] is not None:
            self.model = state["model"]
        else:
            # Reconstruct model from legacy state if present
            if self.algorithm == "bm25+":
                self.model = BM25Plus([[] for _ in range(self.num_documents)], k1=self.k1, b=self.b, delta=self.delta)
            else:
                self.model = BM25Okapi([[] for _ in range(self.num_documents)], k1=self.k1, b=self.b)
            if "idf" in state:
                self.model.idf = state["idf"]
            if "avg_doc_length" in state:
                self.model.avgdl = state["avg_doc_length"]
            if "doc_lengths" in state:
                self.model.doc_len = state["doc_lengths"]

        self.is_built = True
        logger.info(
            f"Successfully loaded index with {self.num_documents:,} documents and "
            f"{len(self.model.idf) if self.model else 0:,} terms."
        )
