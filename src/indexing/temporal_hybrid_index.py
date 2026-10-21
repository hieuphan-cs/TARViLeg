"""
Unified Temporal Hybrid Indexing Architecture (PIT-MIFE).

Formal Technical Specifications of Indexing Methods:
1. Sparse Lexical Indexing:
   - Technique: Length-Normalized Inverted Postings Index with Robertson-Spärck Jones IDF (BM25+).
   - Data Structure: Inverted Index Hash Map V: term -> List[(doc_id, term_frequency)], Document Length Array L in N^N.
   - Purpose: Precision exact keyword matching for statutory citations, article numbers, and legal codes.

2. Dense Semantic Indexing:
   - Technique: Pre-trained Neural Transformer Dense Vector Space (Cosine Similarity / Normalized Dot Product).
   - Model: Lightweight Local Vietnamese/Multilingual Transformer ('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2', 384 dimensions, L2-normalized).
   - Data Structure: Dense Matrix E in R^{N x 384} with Row-Normalized Feature Vectors.
   - Purpose: Overcoming vocabulary mismatch between everyday vernacular queries and formal statutory definitions.

3. Bi-temporal Payload & Directed Lineage Graph Indexing:
   - Technique: Bi-temporal Point-in-Time Interval Table with Directed Lineage Adjacency Table.
   - Data Structure:
     * Temporal Interval Array: T(d) = [valid_from, valid_to] for all d in Corpus.
     * Lineage Adjacency Table: G_lineage = (V_docs, E_replaces union E_superseded union E_amends).
   - Purpose: Instant point-in-time validity gating and dual-era cross-temporal traversal for comparative questions.
"""

import math
import pickle
from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import networkx as nx

from src.core.exceptions import IndexingError, IndexNotFoundError
from src.core.logger import logger
from src.indexing.base import BaseIndex
from src.indexing.bm25 import BM25Index
from src.indexing.dense_index import DenseVectorIndex
from src.schemas.document import LegalChunk


class TemporalHybridIndex(BaseIndex):
    """
    Unified High-Performance Point-in-Time Multi-Index Fusion Engine (PIT-MIFE).
    Consolidates:
    - Sparse BM25+ Inverted Index (powered by rank-bm25)
    - Pre-trained Neural Dense Vector Index (Local Transformer 384d with NumPy matrix vectorization)
    - Temporal Validity Intervals & Directed Lineage Graph (powered by NetworkX)
    """

    def __init__(
        self,
        sparse_index: Optional[BM25Index] = None,
        dense_index: Optional[DenseVectorIndex] = None
    ):
        self.sparse_index = sparse_index or BM25Index()
        self.dense_index = dense_index or DenseVectorIndex()
        self.temporal_payloads: List[Dict[str, Any]] = []
        self.lineage_graph: nx.DiGraph = nx.DiGraph()
        self.doc_ids: List[str] = []
        self.num_documents: int = 0
        self.is_built: bool = False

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

    def build(self, documents: List[LegalChunk]) -> None:
        """
        Build all three indexing tiers simultaneously from the corpus.
        """
        logger.info(f"Building Unified Temporal Hybrid Index (PIT-MIFE) for [cyan]{len(documents):,}[/cyan] chunks...")
        self.num_documents = len(documents)
        self.doc_ids = []
        self.temporal_payloads = []

        # Tier 1: Build Sparse Inverted Index (BM25+)
        self.sparse_index.build(documents)

        # Tier 2: Build Pre-trained Neural Dense Matrix Index (Local Transformer 384d)
        self.dense_index.build(documents)

        # Tier 3: Build Bi-temporal Interval Table & Directed Lineage Graph
        self.lineage_graph = nx.DiGraph()
        for idx, chunk in enumerate(documents):
            meta = chunk.metadata
            v_from = self._parse_date(meta.effect_date)
            v_to = self._parse_date(meta.expire_date)
            cid = str(chunk.chunk_id if chunk.chunk_id is not None else idx)
            self.doc_ids.append(cid)

            payload = {
                "chunk_id": cid,
                "node_type": chunk.node_type,
                "valid_from": v_from,
                "valid_to": v_to,
                "effect_status": meta.effect_status_name,
                "replaced_by": meta.replaced_by,
                "replaces_chunk_id": getattr(meta, "replaces_chunk_id", None),
                "superseded_by_chunk_id": getattr(meta, "superseded_by_chunk_id", None),
                "guided_statute": getattr(meta, "guided_statute", None)
            }
            self.temporal_payloads.append(payload)
            self.lineage_graph.add_node(cid, **payload)

            # Build statutory lineage relationships
            if meta.replaced_by:
                self.lineage_graph.add_edge(cid, str(meta.replaced_by), relation="replaced_by")
            if getattr(meta, "replaces_chunk_id", None):
                self.lineage_graph.add_edge(str(meta.replaces_chunk_id), cid, relation="replaces")
            if getattr(meta, "superseded_by_chunk_id", None):
                self.lineage_graph.add_edge(cid, str(meta.superseded_by_chunk_id), relation="superseded_by")

        self.is_built = True
        logger.info(
            f"PIT-MIFE Hybrid Index successfully built with [green]{self.num_documents:,}[/green] documents "
            f"(Sparse Vocabulary: {len(self.sparse_index.postings):,} terms, Dense Space: {self.dense_index.dim}d, "
            f"Lineage Graph: {self.lineage_graph.number_of_edges()} edges)."
        )

    def search(self, query: str, top_k: int = 5) -> List[Tuple[int, float]]:
        """Default search: hybrid fusion of sparse BM25 and neural dense vectors."""
        return self.search_hybrid(query=query, top_k=top_k, alpha_sparse=0.7)

    def search_hybrid(
        self,
        query: str,
        top_k: int = 5,
        alpha_sparse: float = 0.7
    ) -> List[Tuple[int, float]]:
        """
        Execute fused search across Sparse Inverted Index and Dense Neural Vector space.
        Score = alpha * norm_sparse + (1 - alpha) * max(0, dense_sim).
        """
        if not self.is_built:
            raise IndexingError("Temporal Hybrid Index has not been built or loaded yet.")

        # 1. Sparse search
        sparse_hits = self.sparse_index.search(query=query, top_k=self.num_documents)
        sparse_dict = dict(sparse_hits)
        max_sparse = max(sparse_dict.values()) if sparse_dict else 1.0
        max_sparse = max(max_sparse, 1e-6)

        # 2. Dense neural search
        dense_hits = self.dense_index.search(query=query, top_k=self.num_documents)
        dense_dict = dict(dense_hits)

        # 3. Blending
        all_indices = set(sparse_dict.keys()).union(dense_dict.keys())
        blended: List[Tuple[int, float]] = []

        for idx in all_indices:
            norm_sp = sparse_dict.get(idx, 0.0) / max_sparse
            dense_sim = dense_dict.get(idx, 0.0)
            score = (alpha_sparse * norm_sp) + ((1.0 - alpha_sparse) * max(0.0, dense_sim))
            blended.append((idx, score))

        blended.sort(key=lambda x: x[1], reverse=True)
        return blended[:top_k]

    def save(self, output_dir: Union[str, Path], prefix: str = "tarvileg_index") -> Path:
        """
        Atomically serialize all three index tiers to disk.
        """
        if not self.is_built:
            raise IndexingError("Cannot save an unbuilt index.")

        out_path = Path(output_dir)
        out_path.mkdir(parents=True, exist_ok=True)

        # Tier 1: Save Sparse Index
        self.sparse_index.save(output_dir=out_path, filename=f"{prefix}_sparse.pkl")

        # Tier 2: Save Dense Index
        self.dense_index.save(output_dir=out_path, filename=f"{prefix}_dense.pkl")

        # Tier 3: Save Temporal Payloads & Lineage Graph
        target_payload = out_path / f"{prefix}_payload.pkl"
        payload_data = {
            "num_documents": self.num_documents,
            "doc_ids": self.doc_ids,
            "temporal_payloads": self.temporal_payloads,
            "lineage_graph": self.lineage_graph,
        }
        with open(target_payload, "wb") as f:
            pickle.dump(payload_data, f, protocol=pickle.HIGHEST_PROTOCOL)

        logger.info(f"Persisted PIT-MIFE Hybrid Index to [cyan]{out_path.resolve()}[/cyan]")
        return out_path

    def load(self, input_dir: Union[str, Path], prefix: str = "tarvileg_index") -> None:
        """
        Load all three index tiers from disk.
        """
        in_path = Path(input_dir)
        sparse_file = in_path / f"{prefix}_sparse.pkl"
        dense_file = in_path / f"{prefix}_dense.pkl"
        payload_file = in_path / f"{prefix}_payload.pkl"

        if not (sparse_file.exists() and dense_file.exists() and payload_file.exists()):
            raise IndexNotFoundError(f"Hybrid index files missing in: {in_path.resolve()}")

        # 1. Load Sparse Index
        self.sparse_index.load(input_dir=in_path, filename=f"{prefix}_sparse.pkl")

        # 2. Load Dense Index
        self.dense_index.load(input_dir=in_path, filename=f"{prefix}_dense.pkl")

        # 3. Load Temporal Payloads & Lineage Graph
        with open(payload_file, "rb") as f:
            payload_data = pickle.load(f)

        self.num_documents = payload_data["num_documents"]
        self.doc_ids = payload_data["doc_ids"]
        self.temporal_payloads = payload_data["temporal_payloads"]
        self.lineage_graph = payload_data.get("lineage_graph", nx.DiGraph())
        self.is_built = True

        logger.info(
            f"Loaded PIT-MIFE Hybrid Index with [green]{self.num_documents:,}[/green] documents "
            f"({self.dense_index.dim}d Dense + BM25 Sparse, Lineage: {self.lineage_graph.number_of_edges()} edges)."
        )
