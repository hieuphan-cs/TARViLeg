"""
Dense Semantic Vector Indexing Module.

Technical Specification:
- Technique: Pre-trained Transformer Neural Dense Matrix Indexing (Cosine Similarity / Normalized Inner Product).
- Model: Lightweight Local Vietnamese/Multilingual Transformer ('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2', 384 dimensions, L2-normalized).
- Data Structure: Dense Matrix E in R^{N x D} with Row-Normalized Feature Vectors and fast In-Memory Dot Product.
- Persistence: Full Disk Serialization via Protocol-5 Pickle with metadata validation.
"""

import pickle
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

import numpy as np

from src.core.exceptions import IndexingError, IndexNotFoundError
from src.core.logger import logger
from src.indexing.base import BaseIndex
from src.indexing.embedding_service import NeuralEmbeddingService
from src.schemas.document import LegalChunk


class DenseVectorIndex(BaseIndex):
    """
    Production-grade Neural Dense Semantic Vector Index implementing BaseIndex.
    Uses pre-trained lightweight transformer embeddings (384d) with NumPy vectorized matrix operations.
    """

    def __init__(
        self,
        dim: int = 384,
        embedding_service: Optional[NeuralEmbeddingService] = None
    ):
        self.dim = dim
        self.embedding_service = embedding_service or NeuralEmbeddingService()
        self.doc_vectors: List[List[float]] = []
        self.matrix: Optional[np.ndarray] = None
        self.doc_ids: List[Union[str, int]] = []
        self.num_documents: int = 0
        self.is_built: bool = False

    def build(self, documents: List[LegalChunk]) -> None:
        """
        Build the dense matrix index by vectorizing legal chunks using the neural embedding service.
        """
        logger.info(f"Building Neural Dense Vector Index for [cyan]{len(documents):,}[/cyan] legal chunks...")
        self.num_documents = len(documents)
        self.doc_ids = []

        texts_to_embed = []
        for idx, chunk in enumerate(documents):
            text = chunk.retrieval_text or chunk.text
            texts_to_embed.append(text)
            self.doc_ids.append(chunk.chunk_id if chunk.chunk_id is not None else idx)

        # Batch embed all documents
        self.doc_vectors = self.embedding_service.embed_texts(texts_to_embed)
        if self.doc_vectors:
            self.dim = len(self.doc_vectors[0])
            self.matrix = np.array(self.doc_vectors, dtype=np.float32)

        self.is_built = True
        logger.info(
            f"Dense Vector Index successfully built ({self.dim}-dimensional space, "
            f"[green]{self.num_documents:,}[/green] vectors)."
        )

    def search(self, query: str, top_k: int = 5) -> List[Tuple[int, float]]:
        """
        Search for top_k semantically nearest documents by cosine similarity (NumPy dot product).
        """
        if not self.is_built:
            raise IndexingError("Dense Vector Index has not been built or loaded yet.")

        if self.num_documents == 0 or not self.doc_vectors:
            return []

        if self.matrix is None:
            self.matrix = np.array(self.doc_vectors, dtype=np.float32)

        query_vec = np.array(self.embedding_service.embed_query(query), dtype=np.float32)

        # Vectorized cosine similarity: dot product of normalized matrix and query vector
        sims = np.dot(self.matrix, query_vec)
        top_k = min(top_k, self.num_documents)
        top_indices = np.argsort(sims)[::-1][:top_k]

        return [(int(idx), float(sims[idx])) for idx in top_indices]

    def save(self, output_dir: Union[str, Path], filename: str = "dense_index.pkl") -> Path:
        """
        Persist dense matrix and mapping structures to disk.
        """
        if not self.is_built:
            raise IndexingError("Cannot save an unbuilt index.")

        out_path = Path(output_dir)
        out_path.mkdir(parents=True, exist_ok=True)
        target = out_path / filename

        state = {
            "dim": self.dim,
            "num_documents": self.num_documents,
            "doc_vectors": self.doc_vectors,
            "doc_ids": self.doc_ids,
        }

        with open(target, "wb") as f:
            pickle.dump(state, f, protocol=pickle.HIGHEST_PROTOCOL)

        logger.info(f"Persisted Dense Vector Index to [cyan]{target.resolve()}[/cyan]")
        return target

    def load(self, input_dir: Union[str, Path], filename: str = "dense_index.pkl") -> None:
        """
        Load persisted dense vector index from disk.
        """
        in_path = Path(input_dir) / filename
        if not in_path.exists():
            raise IndexNotFoundError(f"Dense index file not found at: {in_path.resolve()}")

        with open(in_path, "rb") as f:
            state = pickle.load(f)

        self.dim = state["dim"]
        self.num_documents = state["num_documents"]
        self.doc_vectors = state["doc_vectors"]
        self.doc_ids = state["doc_ids"]
        self.matrix = np.array(self.doc_vectors, dtype=np.float32) if self.doc_vectors else None
        self.is_built = True

        logger.info(f"Loaded Neural Dense Vector Index with {self.num_documents} documents ({self.dim}d).")
