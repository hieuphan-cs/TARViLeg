from __future__ import annotations

import math
from datetime import date
from typing import List, Tuple, Optional
from .corpus_loader import ChunkRecord, parse_date


class TARViLegRetriever:
    """Proposed Retrieval Method in TARViLeg Docx:
    Combines dense semantic similarity with temporal validity & reranking score.
    Total Score = Semantic Score + alpha * Temporal Score.
    """

    def __init__(self, semantic_retriever, alpha: float = 0.6):
        self.semantic_retriever = semantic_retriever
        self.alpha = alpha

    def compute_temporal_score(self, target_date: Optional[date], rec: ChunkRecord, operator: str = "exact") -> float:
        """Calculates temporal alignment score between query time and chunk validity interval."""
        if not target_date:
            # If no target date, neutral score
            return 0.5

        eff = rec.effect_date
        exp = rec.expire_date

        # Case 1: Target date falls strictly within chunk validity
        is_effective = (eff is None or target_date >= eff) and (exp is None or target_date < exp)
        if is_effective:
            if operator in ("exact", "after", None):
                return 1.0
            elif operator == "before":
                # If operator is 'before', prefers chunks in effect before the anchor
                return 0.3

        # Case 2: Chunk has expired (Obsolete law)
        if exp and target_date >= exp:
            years_expired = (target_date - exp).days / 365.25
            # Decay penalty: older laws get lower scores
            return max(0.0, 0.4 * math.exp(-0.2 * years_expired))

        # Case 3: Chunk is not yet in effect
        if eff and target_date < eff:
            years_ahead = (eff - target_date).days / 365.25
            if operator == "before":
                return 0.9  # Exactly what operator='before' looks for
            return max(0.0, 0.2 * math.exp(-0.3 * years_ahead))

        return 0.5

    def retrieve(
        self,
        query: str,
        target_time: Optional[str] = None,
        operator: str = "exact",
        top_k: int = 10,
        candidate_pool: List[ChunkRecord] = None,
    ) -> List[Tuple[ChunkRecord, float]]:
        # 1. Get base semantic scores
        base_results = self.semantic_retriever.retrieve(
            query=query,
            top_k=len(candidate_pool) if candidate_pool else 100,
            candidate_pool=candidate_pool,
        )

        t_date = parse_date(target_time)

        # 2. Combine Semantic Score + Temporal Reranking Score
        reranked = []
        for rec, sem_score in base_results:
            temp_score = self.compute_temporal_score(t_date, rec, operator=operator)
            total_score = (1.0 - self.alpha) * sem_score + self.alpha * temp_score
            reranked.append((rec, total_score))

        reranked.sort(key=lambda x: x[1], reverse=True)
        return reranked[:top_k]
