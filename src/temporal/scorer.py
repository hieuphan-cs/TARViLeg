"""
Temporal Scorer and Re-ranking Engine.
Calculates temporal alignment scores and combines lexical (BM25) with temporal signals.
"""

from datetime import date
from typing import Optional
from src.core.config import settings
from src.schemas.document import LegalMetadata
from src.schemas.query import TemporalConstraint, TemporalIntent
from src.temporal.validity import LegalValidityChecker, ValidityStatus


class TemporalScorer:
    """
    Scorer for computing time-aware relevance adjustments.
    """

    def __init__(self, validity_checker: Optional[LegalValidityChecker] = None):
        self.validity_checker = validity_checker or LegalValidityChecker()
        self.config = settings.temporal

    def score_document(
        self,
        metadata: LegalMetadata,
        temporal_constraint: TemporalConstraint
    ) -> float:
        """
        Compute temporal alignment score in range [0.0, 1.0+].
        """
        intent = temporal_constraint.intent
        target_date = temporal_constraint.target_date
        target_year = temporal_constraint.target_year

        # Case 1: Query specifically mentions a historical point in time (e.g. 2017)
        if intent == TemporalIntent.HISTORICAL_POINT:
            status = self.validity_checker.check_validity_at_point(
                metadata=metadata,
                target_date=target_date,
                target_year=target_year
            )

            if status == ValidityStatus.ACTIVE_AT_TARGET:
                return self.config.validity_weights.active_match
            elif status == ValidityStatus.FUTURE_AT_TARGET:
                return self.config.validity_weights.future_law
            elif status == ValidityStatus.EXPIRED_AT_TARGET:
                return self.config.validity_weights.expired_law
            else:
                return self.config.validity_weights.unknown_validity

        # Case 2: Query asks for current / latest law or comparison
        if intent in (TemporalIntent.CURRENT_LAW, TemporalIntent.UNSPECIFIED):
            status = self.validity_checker.check_validity_at_point(
                metadata=metadata,
                target_date=date.today()
            )

            if status in (ValidityStatus.ACTIVE_AT_TARGET, ValidityStatus.CURRENTLY_ACTIVE):
                score = self.config.validity_weights.active_match
                # Add recency boost if effect_date is modern
                effect_d = self.validity_checker.parse_legal_date(metadata.effect_date)
                if effect_d and effect_d.year >= 2015:
                    score += self.config.current_law_recency_boost
                return score
            elif status in (ValidityStatus.EXPIRED_AT_TARGET, ValidityStatus.CURRENTLY_EXPIRED):
                return self.config.validity_weights.expired_law
            elif status == ValidityStatus.FUTURE_AT_TARGET:
                return self.config.validity_weights.future_law
            else:
                return self.config.validity_weights.unknown_validity

        # Case 3: Comparison (both active and expired historical laws are relevant)
        if intent == TemporalIntent.COMPARISON:
            return 1.0

        return 0.8

    def blend_scores(
        self,
        normalized_bm25: float,
        temporal_score: float,
        alpha: Optional[float] = None
    ) -> float:
        """
        Combine normalized BM25 score and temporal alignment score.
        """
        alpha_val = alpha if alpha is not None else self.config.alpha_bm25_weight
        beta_val = 1.0 - alpha_val
        return (alpha_val * normalized_bm25) + (beta_val * temporal_score)
