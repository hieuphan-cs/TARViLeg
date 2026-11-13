import os
import torch
import numpy as np
from sentence_transformers import SentenceTransformer
from .bm25 import format_chunk_text

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

class DenseRanker:
    def __init__(self, model_path, chunk_texts, max_seq_length=512, device=None):
        if device is None:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device
            
        self.model = SentenceTransformer(model_path, device=self.device)
        self.model.max_seq_length = max_seq_length
        if self.device == "cuda":
            self.model = self.model.half()
            
        self.chunk_texts = chunk_texts
        self.cache = {}

    def precompute_embeddings(self, unique_candidates, batch_size=16):
        cids_to_encode = [c["chunk_id"] for c in unique_candidates if c["chunk_id"] not in self.cache]
        if not cids_to_encode:
            return

        texts = []
        for c in unique_candidates:
            if c["chunk_id"] in cids_to_encode:
                texts.append(format_chunk_text(c, self.chunk_texts))

        with torch.inference_mode():
            embs = self.model.encode(
                texts,
                batch_size=batch_size,
                normalize_embeddings=True,
                show_progress_bar=False,
                device=self.device
            )
        for cid, emb in zip(cids_to_encode, embs):
            self.cache[cid] = emb
        if self.device == "cuda":
            torch.cuda.empty_cache()

    def rank(self, query, candidates):
        cids = [c["chunk_id"] for c in candidates]
        missing = [c for c in candidates if c["chunk_id"] not in self.cache]
        if missing:
            self.precompute_embeddings(missing)

        c_embs = np.array([self.cache[cid] for cid in cids])
        with torch.inference_mode():
            q_emb = self.model.encode([query], normalize_embeddings=True, show_progress_bar=False, device=self.device)[0]
        
        sims = c_embs @ q_emb
        ranked_indices = np.argsort(-sims)
        return [(candidates[i], float(sims[i])) for i in ranked_indices]
