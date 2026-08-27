"""
High-performance BM25 / BM25+ Inverted Index Engine with Disk Persistence.
"""

import heapq
import math
import pickle
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple, Union

from src.core.exceptions import IndexingError, IndexNotFoundError
from src.core.logger import logger
from src.indexing.base import BaseIndex
from src.ingestion.tokenizer import VietnameseLegalTokenizer, default_tokenizer
from src.schemas.document import LegalChunk


class BM25Index(BaseIndex):
    """
    Production-grade BM25+ / Okapi BM25 Index with full persistence support.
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

        # Index State
        self.num_documents: int = 0
        self.avg_doc_length: float = 0.0
        self.doc_lengths: List[int] = []
        self.doc_ids: List[Union[str, int]] = []
        self.postings: Dict[str, List[Tuple[int, int]]] = defaultdict(list)
        self.idf: Dict[str, float] = {}
        self.is_built: bool = False

    def build(self, documents: List[LegalChunk]) -> None:
        """
        Build the inverted index from a list of LegalChunk objects.
        """
        logger.info(f"Building BM25 Index ({self.algorithm}) for [cyan]{len(documents):,}[/cyan] documents...")
        self.num_documents = len(documents)
        self.doc_lengths = []
        self.doc_ids = []
        self.postings = defaultdict(list)
        self.idf = {}

        total_tokens = 0

        for doc_index, chunk in enumerate(documents):
            # Prioritize retrieval_text over raw text
            text_to_index = chunk.retrieval_text or chunk.text
            tokens = self.tokenizer.tokenize(text_to_index)
            term_counts = Counter(tokens)
            doc_len = len(tokens)

            self.doc_lengths.append(doc_len)
            self.doc_ids.append(chunk.chunk_id if chunk.chunk_id is not None else doc_index)
            total_tokens += doc_len

            for term, count in term_counts.items():
                self.postings[term].append((doc_index, count))

        if self.num_documents > 0:
            self.avg_doc_length = total_tokens / self.num_documents

        # Precompute Lucene/Robertson-Jones IDF for all vocabulary terms
        for term, posting_list in self.postings.items():
            doc_freq = len(posting_list)
            # Standard Robertson-Spärck Jones IDF with smoothing
            self.idf[term] = math.log(
                1.0 + (self.num_documents - doc_freq + 0.5) / (doc_freq + 0.5)
            )

        self.is_built = True
        logger.info(
            f"BM25 Index ready. Vocabulary size: [green]{len(self.postings):,}[/green] terms, "
            f"Avg doc length: [yellow]{self.avg_doc_length:.1f}[/yellow] tokens."
        )

    def search(self, query: str, top_k: int = 5) -> List[Tuple[int, float]]:
        """
        Search for top_k relevant documents for a given query text.
        Returns list of (doc_index, score) sorted descending by score.
        """
        if not self.is_built:
            raise IndexingError("BM25 Index has not been built or loaded yet.")

        tokens = self.tokenizer.tokenize(query)
        if not tokens or self.avg_doc_length == 0 or self.num_documents == 0:
            return []

        query_terms = set(tokens)
        doc_scores: Dict[int, float] = defaultdict(float)

        for term in query_terms:
            if term not in self.postings:
                continue

            term_idf = self.idf[term]
            for doc_index, term_frequency in self.postings[term]:
                doc_len = self.doc_lengths[doc_index]
                
                # Normalization factor
                norm_factor = 1.0 - self.b + self.b * (doc_len / self.avg_doc_length)
                denominator = term_frequency + self.k1 * norm_factor

                if self.algorithm == "bm25+":
                    # BM25+ formulation: tf_part + delta
                    tf_part = (term_frequency * (self.k1 + 1.0)) / denominator + self.delta
                else:
                    # Standard Okapi BM25 formulation
                    tf_part = (term_frequency * (self.k1 + 1.0)) / denominator

                doc_scores[doc_index] += term_idf * tf_part

        if not doc_scores:
            return []

        return heapq.nlargest(top_k, doc_scores.items(), key=lambda x: x[1])

    def save(self, output_dir: Union[str, Path], filename: str = "bm25_index.pkl") -> Path:
        """
        Serialize index to disk for instant loading in future sessions.
        """
        if not self.is_built:
            raise IndexingError("Cannot save an unbuilt index.")

        out_path = Path(output_dir)
        out_path.mkdir(parents=True, exist_ok=True)
        file_target = out_path / filename

        state = {
            "k1": self.k1,
            "b": self.b,
            "delta": self.delta,
            "algorithm": self.algorithm,
            "num_documents": self.num_documents,
            "avg_doc_length": self.avg_doc_length,
            "doc_lengths": self.doc_lengths,
            "doc_ids": self.doc_ids,
            "postings": dict(self.postings),
            "idf": self.idf,
        }

        with open(file_target, "wb") as f:
            pickle.dump(state, f, protocol=pickle.HIGHEST_PROTOCOL)

        logger.info(f"Persisted BM25 Index to [cyan]{file_target.resolve()}[/cyan]")
        return file_target

    def load(self, input_dir: Union[str, Path], filename: str = "bm25_index.pkl") -> None:
        """
        Load serialized index from disk.
        """
        in_path = Path(input_dir) / filename
        if not in_path.exists():
            raise IndexNotFoundError(f"BM25 index file not found at: {in_path.resolve()}")

        logger.info(f"Loading BM25 Index from: [cyan]{in_path.resolve()}[/cyan]")
        with open(in_path, "rb") as f:
            state = pickle.load(f)

        self.k1 = state["k1"]
        self.b = state["b"]
        self.delta = state.get("delta", 0.25)
        self.algorithm = state.get("algorithm", "bm25+")
        self.num_documents = state["num_documents"]
        self.avg_doc_length = state["avg_doc_length"]
        self.doc_lengths = state["doc_lengths"]
        self.doc_ids = state.get("doc_ids", list(range(self.num_documents)))
        self.postings = defaultdict(list, state["postings"])
        self.idf = state["idf"]
        self.is_built = True

        logger.info(
            f"Successfully loaded index with [green]{self.num_documents:,}[/green] documents and "
            f"[green]{len(self.postings):,}[/green] terms."
        )
