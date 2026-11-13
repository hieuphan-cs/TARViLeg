import os
from .bm25 import format_chunk_text

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

class CrossEncoderRanker:
    def __init__(self, model_path, chunk_texts, device="cuda"):
        self.chunk_texts = chunk_texts
        self.device = device
        self.model = None
        self.model_path = model_path
        try:
            from sentence_transformers import CrossEncoder
            self.model = CrossEncoder(model_path, device=self.device)
        except Exception as e:
            self.model = None

    def is_available(self):
        return self.model is not None

    def rank(self, query, candidates):
        if not self.model:
            return [(c, 0.0) for c in candidates]

        doc_texts = [format_chunk_text(c, self.chunk_texts) for c in candidates]
        pairs = [[query, text] for text in doc_texts]
        scores = self.model.predict(pairs, show_progress_bar=False)
        
        ranked_indices = sorted(range(len(candidates)), key=lambda i: scores[i], reverse=True)
        return [(candidates[i], float(scores[i])) for i in ranked_indices]

