import gc
import os
import numpy as np
import torch
from sentence_transformers import SentenceTransformer
from .bm25 import format_chunk_text

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"


class DenseRanker:
    def __init__(self, model_path, chunk_texts, max_seq_length=512, query_prefix="", doc_prefix="", device=None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.model = SentenceTransformer(model_path, device=self.device)
        self.model.max_seq_length = max_seq_length
        if self.device == "cuda":
            self.model = self.model.half()
        self.chunk_texts = chunk_texts
        self.query_prefix = query_prefix
        self.doc_prefix = doc_prefix
        self.cache = {}
        self.corpus_cids = []
        self.corpus_embs = None

    def encode_corpus(self, corpus, batch_size=32):
        texts = [self.doc_prefix + format_chunk_text(c, self.chunk_texts) for c in corpus]
        with torch.inference_mode():
            embs = self.model.encode(
                texts,
                batch_size=batch_size,
                normalize_embeddings=True,
                show_progress_bar=False,
                device=self.device,
            )
        self.corpus_embs = np.asarray(embs, dtype=np.float32)
        self.corpus_cids = [c["chunk_id"] for c in corpus]
        for cid, emb in zip(self.corpus_cids, self.corpus_embs):
            self.cache[cid] = emb
        if self.device == "cuda":
            torch.cuda.empty_cache()

    def score_all_queries(self, queries, batch_size=32):
        prefixed = [self.query_prefix + q for q in queries]
        with torch.inference_mode():
            q_embs = self.model.encode(
                prefixed,
                batch_size=batch_size,
                normalize_embeddings=True,
                show_progress_bar=False,
                device=self.device,
            )
        q_mat = np.asarray(q_embs, dtype=np.float32)
        return q_mat @ self.corpus_embs.T

    def release(self):
        if hasattr(self, "model") and self.model is not None:
            del self.model
            self.model = None
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    def precompute_embeddings(self, unique_candidates, batch_size=16):
        missing = [c for c in unique_candidates if c["chunk_id"] not in self.cache]
        if not missing:
            return
        texts = [self.doc_prefix + format_chunk_text(c, self.chunk_texts) for c in missing]
        with torch.inference_mode():
            embs = self.model.encode(
                texts,
                batch_size=batch_size,
                normalize_embeddings=True,
                show_progress_bar=False,
                device=self.device,
            )
        for c, emb in zip(missing, embs):
            self.cache[c["chunk_id"]] = np.asarray(emb, dtype=np.float32)
        if self.device == "cuda":
            torch.cuda.empty_cache()

    def rank(self, query, candidates):
        missing = [c for c in candidates if c["chunk_id"] not in self.cache]
        if missing:
            self.precompute_embeddings(missing)
        c_embs = np.array([self.cache[c["chunk_id"]] for c in candidates])
        with torch.inference_mode():
            q_emb = self.model.encode(
                [self.query_prefix + query],
                normalize_embeddings=True,
                show_progress_bar=False,
                device=self.device,
            )[0]
        sims = c_embs @ q_emb
        order = np.argsort(-sims)
        return [(candidates[int(i)], float(sims[i])) for i in order]
