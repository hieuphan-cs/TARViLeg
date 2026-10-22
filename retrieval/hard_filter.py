from __future__ import annotations

from datetime import date
from typing import List, Tuple, Optional
from .corpus_loader import ChunkRecord, parse_date


class HardBooleanFilterRetriever:
    """Baseline: Filters out all chunks where target_date is outside [effect_date, expire_date]."""

    def __init__(self, base_retriever):
        self.base_retriever = base_retriever

    def retrieve(self, query: str, target_time: Optional[str] = None, top_k: int = 10, candidate_pool: List[ChunkRecord] = None) -> List[Tuple[ChunkRecord, float]]:
        base_results = self.base_retriever.retrieve(query, top_k=len(candidate_pool) if candidate_pool else 100, candidate_pool=candidate_pool)
        t_date = parse_date(target_time)

        if not t_date:
            return base_results[:top_k]

        filtered = []
        for rec, score in base_results:
            eff = rec.effect_date
            exp = rec.expire_date

            # Hard filter check
            is_valid = True
            if eff and t_date < eff:
                is_valid = False
            if exp and t_date >= exp:
                is_valid = False

            if is_valid:
                filtered.append((rec, score))

        return filtered[:top_k]
