"""
Abstract Base Index Interface for TARViLeg.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, List, Tuple, Union
from src.schemas.document import LegalChunk


class BaseIndex(ABC):
    """
    Abstract Interface for Search Indices (BM25, Dense Vector, Hybrid).
    """

    @abstractmethod
    def build(self, documents: List[LegalChunk]) -> None:
        """Build the index from a list of documents/chunks."""
        pass

    @abstractmethod
    def search(self, query: str, top_k: int = 5) -> List[Tuple[int, float]]:
        """Search query against index and return (doc_index, score) pairs."""
        pass

    @abstractmethod
    def save(self, output_dir: Union[str, Path]) -> None:
        """Persist index structures to disk."""
        pass

    @abstractmethod
    def load(self, input_dir: Union[str, Path]) -> None:
        """Load persisted index structures from disk."""
        pass
