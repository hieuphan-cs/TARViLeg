"""
Ingestion module for loading, parsing, and tokenizing Vietnamese legal corpora.
"""

from src.ingestion.legal_parser import LegalDocumentParser
from src.ingestion.loader import LegalDocumentLoader
from src.ingestion.tokenizer import (
    VietnameseLegalTokenizer,
    default_tokenizer,
    tokenize,
)

__all__ = [
    "VietnameseLegalTokenizer",
    "default_tokenizer",
    "tokenize",
    "LegalDocumentLoader",
    "LegalDocumentParser",
]
