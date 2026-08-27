"""
Indexing package for TARViLeg.
"""

from src.indexing.base import BaseIndex
from src.indexing.bm25 import BM25Index

__all__ = ["BaseIndex", "BM25Index"]
