"""
Vietnamese Legal Tokenizer module with Unicode normalization, abbreviation expansion, and token extraction.
"""

import re
import unicodedata
from typing import List, Optional, Set

# Common Vietnamese Legal Abbreviations
LEGAL_ABBREVIATIONS = {
    "blhs": "bộ luật hình sự",
    "blds": "bộ luật dân sự",
    "bllđ": "bộ luật lao động",
    "bltths": "bộ luật tố tụng hình sự",
    "blttds": "bộ luật tố tụng dân sự",
    "nđ-cp": "nghị định chính phủ",
    "nd-cp": "nghị định chính phủ",
    "tt-bca": "thông tư bộ công an",
    "tt-btc": "thông tư bộ tài chính",
    "qh13": "quốc hội 13",
    "qh14": "quốc hội 14",
    "qh15": "quốc hội 15",
    "hđnd": "hội đồng nhân dân",
    "ubnd": "ủy ban nhân dân",
}

# Basic Vietnamese Legal Stopwords
DEFAULT_STOPWORDS: Set[str] = {
    "là", "của", "và", "các", "có", "được", "trong", "để", "với", "cho",
    "về", "người", "khi", "theo", "này", "đó", "những", "như", "tại", "thì",
    "ở", "hoặc", "sau", "trước", "do", "từ", "nếu", "bởi", "lại", "ra"
}


class VietnameseLegalTokenizer:
    """
    Tokenizer optimized for Vietnamese Legal Information Retrieval.
    """

    def __init__(
        self,
        expand_abbreviations: bool = True,
        remove_stopwords: bool = False,
        stopwords: Optional[Set[str]] = None
    ):
        self.expand_abbreviations = expand_abbreviations
        self.remove_stopwords = remove_stopwords
        self.stopwords = stopwords or DEFAULT_STOPWORDS

    def normalize(self, text: str) -> str:
        """
        Normalize text: Unicode NFKC, lowercased, and whitespace normalized.
        """
        if not text:
            return ""
        # Standardize Unicode
        text = unicodedata.normalize("NFKC", text).lower()
        
        # Expand common legal abbreviations if enabled
        if self.expand_abbreviations:
            for abbr, expanded in LEGAL_ABBREVIATIONS.items():
                pattern = r"\b" + re.escape(abbr) + r"\b"
                text = re.sub(pattern, f"{abbr} {expanded}", text)

        return text

    def tokenize(self, text: str) -> List[str]:
        """
        Tokenize normalized Vietnamese legal text into tokens.
        Preserves Vietnamese characters, numbers, and compound legal terms.
        """
        normalized_text = self.normalize(text)
        if not normalized_text:
            return []

        # Extract words and alphanumeric tokens (including Vietnamese accented characters)
        tokens = re.findall(r"[^\W_]+", normalized_text, flags=re.UNICODE)

        if self.remove_stopwords:
            tokens = [t for t in tokens if t not in self.stopwords]

        return tokens


# Global default tokenizer instance
default_tokenizer = VietnameseLegalTokenizer()


def tokenize(text: str) -> List[str]:
    """Helper functional interface for quick tokenization."""
    return default_tokenizer.tokenize(text)
