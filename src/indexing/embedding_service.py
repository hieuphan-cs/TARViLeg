"""
Neural Embedding Service for TARViLeg.
Uses a lightweight, high-performance local transformer model for Vietnamese & multilingual text:
'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2' (384 dimensions, ~118MB).
Runs 100% locally and offline (GPU/CUDA or CPU), with persistent disk-caching to allow infinite repeat runs.
"""

import hashlib
import math
import os
import pickle
from pathlib import Path
from typing import Dict, List, Optional, Union

import torch
import torch.nn.functional as F

from src.core.logger import logger


class NeuralEmbeddingService:
    """
    Lightweight, Offline Neural Embedding Service for Vietnamese Legal NLP.
    
    Default Model:
        'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'
        - Dimensions: 384
        - Model Size: ~118 MB (Lightweight & ultra-fast)
        - Runs on: CUDA (GPU) if available, otherwise CPU
        - 100% offline, zero API costs, zero rate limits, unlimited re-use.
        
    Also supports custom HuggingFace models such as 'bkai-foundation-models/vietnamese-bi-encoder'.
    """

    DEFAULT_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    DEFAULT_DIM = 384

    def __init__(
        self,
        model_name: Optional[str] = None,
        cache_dir: Union[str, Path] = "storage/embedding_cache",
        use_cache: bool = True,
        device: Optional[str] = None
    ):
        self.model_name = model_name or self.DEFAULT_MODEL_NAME
        self.cache_dir = Path(cache_dir)
        self.use_cache = use_cache
        
        # Safe filename for cache based on model
        safe_model_tag = self.model_name.replace("/", "_").replace("-", "_")
        self.cache_file = self.cache_dir / f"{safe_model_tag}_embeddings.pkl"
        self.cache: Dict[str, List[float]] = {}
        
        # Hardware device selection
        if device:
            self.device = device
        else:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"

        # Model and tokenizer instances
        self.tokenizer = None
        self.model = None

        # Load disk cache if exists
        self._load_cache()

    def _init_model(self) -> None:
        """Lazy load model on first inference to keep imports instant."""
        if self.model is not None and self.tokenizer is not None:
            return

        try:
            from transformers import AutoModel, AutoTokenizer
            logger.info(f"Loading local embedding model: [cyan]{self.model_name}[/cyan] on [green]{self.device.upper()}[/green]...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModel.from_pretrained(self.model_name).to(self.device)
            self.model.eval()
            logger.info(f"Loaded embedding model [cyan]{self.model_name}[/cyan] successfully.")
        except Exception as e:
            logger.warning(f"Could not load HuggingFace model '{self.model_name}' ({e}). Falling back to deterministic vectors.")
            self.tokenizer = None
            self.model = None

    def _hash_key(self, text: str) -> str:
        return hashlib.sha256(text.strip().encode("utf-8")).hexdigest()

    def _load_cache(self) -> None:
        if self.use_cache and self.cache_file.exists():
            try:
                with open(self.cache_file, "rb") as f:
                    self.cache = pickle.load(f)
                logger.debug(f"Loaded {len(self.cache):,} cached neural embeddings from {self.cache_file.name}.")
            except Exception as e:
                logger.warning(f"Failed to load embedding cache: {e}")
                self.cache = {}

    def _save_cache(self) -> None:
        if self.use_cache:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            try:
                with open(self.cache_file, "wb") as f:
                    pickle.dump(self.cache, f, protocol=pickle.HIGHEST_PROTOCOL)
            except Exception as e:
                logger.warning(f"Failed to save embedding cache: {e}")

    def _mean_pooling(self, model_output, attention_mask):
        """Mean Pooling - Take attention mask into account for correct averaging."""
        token_embeddings = model_output[0]
        input_mask_expanded = attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()
        return torch.sum(token_embeddings * input_mask_expanded, 1) / torch.clamp(input_mask_expanded.sum(1), min=1e-9)

    def _l2_normalize(self, vec: List[float]) -> List[float]:
        norm = math.sqrt(sum(x * x for x in vec))
        if norm > 1e-9:
            return [x / norm for x in vec]
        return vec

    def _local_fallback_embed(self, text: str) -> List[float]:
        """Deterministic subword feature vector in case transformer fails."""
        dim = self.DEFAULT_DIM
        vec = [0.0] * dim
        tokens = text.lower().split()
        for i, tok in enumerate(tokens):
            h = hash(tok) % dim
            vec[h] += 1.0 / (1.0 + math.log1p(i))
        return self._l2_normalize(vec)

    def embed_texts(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        """
        Embed a batch of texts using local transformer model with automatic disk-caching.
        Returns list of L2-normalized dense embedding vectors (384 dimensions).
        """
        if not texts:
            return []

        results: List[Optional[List[float]]] = [None] * len(texts)
        missing_indices: List[int] = []
        missing_texts: List[str] = []

        # 1. Lookup Disk Cache
        for idx, t in enumerate(texts):
            key = self._hash_key(t)
            if self.use_cache and key in self.cache:
                results[idx] = self.cache[key]
            else:
                missing_indices.append(idx)
                missing_texts.append(t)

        # 2. Local Model Inference for Cache Misses
        if missing_texts:
            self._init_model()

            if self.model is not None and self.tokenizer is not None:
                try:
                    for i in range(0, len(missing_texts), batch_size):
                        batch = missing_texts[i : i + batch_size]
                        encoded_input = self.tokenizer(
                            batch,
                            padding=True,
                            truncation=True,
                            max_length=512,
                            return_tensors="pt"
                        ).to(self.device)

                        with torch.no_grad():
                            model_output = self.model(**encoded_input)

                        sentence_embeddings = self._mean_pooling(model_output, encoded_input["attention_mask"])
                        sentence_embeddings = F.normalize(sentence_embeddings, p=2, dim=1)
                        emb_matrix = sentence_embeddings.cpu().numpy().tolist()

                        for sub_idx, emb in enumerate(emb_matrix):
                            global_orig_idx = missing_indices[i + sub_idx]
                            results[global_orig_idx] = emb
                            if self.use_cache:
                                self.cache[self._hash_key(texts[global_orig_idx])] = emb

                    self._save_cache()
                except Exception as e:
                    logger.warning(f"Inference failed with model '{self.model_name}' ({e}). Falling back.")
                    for orig_idx in missing_indices:
                        results[orig_idx] = self._local_fallback_embed(texts[orig_idx])
            else:
                for orig_idx in missing_indices:
                    results[orig_idx] = self._local_fallback_embed(texts[orig_idx])

        # Fill any remaining Nones
        final_results: List[List[float]] = []
        for r in results:
            if r is not None:
                final_results.append(r)
            else:
                final_results.append([0.0] * self.DEFAULT_DIM)

        return final_results

    def embed_query(self, query: str) -> List[float]:
        """Embed a single query text."""
        return self.embed_texts([query])[0]
