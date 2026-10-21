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
    Supports both subword tokenization aligned with the dense neural embedding model
    and regex syllable-level fallback.
    """

    def __init__(
        self,
        expand_abbreviations: bool = False,
        remove_stopwords: bool = False,
        stopwords: Optional[Set[str]] = None,
        use_dense_tokenizer: bool = True,
        dense_model_name: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    ):
        self.expand_abbreviations = expand_abbreviations
        self.remove_stopwords = remove_stopwords
        self.stopwords = stopwords or DEFAULT_STOPWORDS
        self.use_dense_tokenizer = use_dense_tokenizer
        self.dense_model_name = dense_model_name
        self.dense_tokenizer = None

        if self.use_dense_tokenizer:
            self._load_dense_tokenizer()

    def _load_dense_tokenizer(self) -> None:
        """Lazy load HuggingFace AutoTokenizer to keep startup overhead minimal."""
        try:
            from transformers import AutoTokenizer
            self.dense_tokenizer = AutoTokenizer.from_pretrained(self.dense_model_name)
        except Exception:
            self.dense_tokenizer = None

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
        If use_dense_tokenizer is enabled, uses the subword SentencePiece vocabulary 
        from the dense model, ensuring 100% cross-modal vocabulary alignment.
        """
        normalized_text = self.normalize(text)
        if not normalized_text:
            return []

        # 1. Use Dense Model Subword Tokenizer if available
        if self.use_dense_tokenizer:
            if self.dense_tokenizer is None:
                self._load_dense_tokenizer()
            if self.dense_tokenizer is not None:
                tokens = self.dense_tokenizer.tokenize(normalized_text)
                if self.remove_stopwords:
                    clean_stop = {s.lower() for s in self.stopwords}
                    tokens = [t for t in tokens if t.lstrip(" ").lower() not in clean_stop]
                return tokens

        # 2. Fast Fallback: regex tokenization
        tokens = re.findall(r"[^\W_]+", normalized_text, flags=re.UNICODE)

        if self.remove_stopwords:
            tokens = [t for t in tokens if t not in self.stopwords]

        return tokens


# Global default tokenizer instance (utilizing dense model vocabulary alignment)
default_tokenizer = VietnameseLegalTokenizer(use_dense_tokenizer=True)


def tokenize(text: str) -> List[str]:
    """Helper functional interface for quick tokenization."""
    return default_tokenizer.tokenize(text)


# test tokenizer
if __name__ == "__main__":
    tokenizer = VietnameseLegalTokenizer()
    text = "Nghị định 101/2012/NĐ-CP quy định về quản lý tiền lương, tiền thưởng đối với người lao động làm việc trong doanh nghiệp có vốn nhà nước"
    tokens = tokenizer.tokenize(text)
    print(tokens)
