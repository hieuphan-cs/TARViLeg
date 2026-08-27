"""
Abstract Base Retriever Interface for TARViLeg.
"""

from abc import ABC, abstractmethod
from typing import List, Union
from src.schemas.query import UserQuery
from src.schemas.response import RetrievalResult


class BaseRetriever(ABC):
    """
    Abstract Interface for Retrievers in TARViLeg.
    """

    @abstractmethod
    def retrieve(self, query: Union[str, UserQuery], top_k: int = 5) -> RetrievalResult:
        """
        Execute retrieval for a given query and return structured RetrievalResult.
        """
        pass
