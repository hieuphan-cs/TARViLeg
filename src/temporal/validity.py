"""
Legal Document Temporal Validity Checker.
Evaluates whether a legal document or article was legally in force at a given reference point in time.
"""

import re
from datetime import date, datetime
from enum import Enum
from typing import Optional, Tuple
from src.schemas.document import LegalMetadata


class ValidityStatus(str, Enum):
    ACTIVE_AT_TARGET = "active_at_target"       # Đang có hiệu lực tại thời điểm tra cứu
    FUTURE_AT_TARGET = "future_at_target"       # Chưa có hiệu lực tại thời điểm tra cứu
    EXPIRED_AT_TARGET = "expired_at_target"     # Đã hết hiệu lực trước thời điểm tra cứu
    CURRENTLY_ACTIVE = "currently_active"       # Hiện còn hiệu lực
    CURRENTLY_EXPIRED = "currently_expired"     # Hiện đã hết hiệu lực
    UNKNOWN = "unknown"                         # Không đủ dữ liệu ngày hiệu lực


class LegalValidityChecker:
    """
    Evaluator for Vietnamese legal validity across time.
    """

    @staticmethod
    def parse_legal_date(date_str: Optional[str]) -> Optional[date]:
        """
        Safely parse various Vietnamese legal date string formats into datetime.date.
        """
        if not date_str or not isinstance(date_str, str):
            return None

        date_str = date_str.strip()

        # Format: DD/MM/YYYY or DD-MM-YYYY
        dmy_match = re.match(r"^(\d{1,2})[/-](\d{1,2})[/-](\d{4})$", date_str)
        if dmy_match:
            d, m, y = map(int, dmy_match.groups())
            try:
                return date(y, m, d)
            except ValueError:
                return None

        # Format: YYYY-MM-DD
        ymd_match = re.match(r"^(\d{4})-(\d{1,2})-(\d{1,2})$", date_str)
        if ymd_match:
            y, m, d = map(int, ymd_match.groups())
            try:
                return date(y, m, d)
            except ValueError:
                return None

        # Format: Just Year (e.g. "2015" or "Năm 2015")
        year_match = re.search(r"\b(\d{4})\b", date_str)
        if year_match:
            y = int(year_match.group(1))
            return date(y, 1, 1)

        return None

    def check_validity_at_point(
        self,
        metadata: LegalMetadata,
        target_date: Optional[date] = None,
        target_year: Optional[int] = None
    ) -> ValidityStatus:
        """
        Check if the document is active at a specified point in time (target_date or target_year).
        """
        effect_d = self.parse_legal_date(metadata.effect_date)
        expire_d = self.parse_legal_date(metadata.expire_date)

        # If no specific target date, synthesize from target_year
        if not target_date and target_year:
            target_date = date(target_year, 7, 1) # Mid-year point for evaluation

        # If still no target date, check overall current status
        if not target_date:
            status_name = (metadata.effect_status_name or "").lower()
            if "hết hiệu lực" in status_name or "bị thay thế" in status_name or "bãi bỏ" in status_name:
                return ValidityStatus.CURRENTLY_EXPIRED
            if "còn hiệu lực" in status_name or "đang có hiệu lực" in status_name:
                return ValidityStatus.CURRENTLY_ACTIVE
            return ValidityStatus.UNKNOWN

        # 1. Compare against Effect Date
        if effect_d and target_date < effect_d:
            # The query time is BEFORE the law took effect
            return ValidityStatus.FUTURE_AT_TARGET

        # 2. Compare against Expire Date
        if expire_d and target_date >= expire_d:
            # The query time is AFTER the law expired
            return ValidityStatus.EXPIRED_AT_TARGET

        # 3. Check status name clues if dates are partially missing
        status_name = (metadata.effect_status_name or "").lower()
        if not effect_d and "chưa có hiệu lực" in status_name:
            return ValidityStatus.FUTURE_AT_TARGET

        # 4. If within [effect_date, expire_date] or effect_d <= target_date without expiration:
        if effect_d and target_date >= effect_d:
            return ValidityStatus.ACTIVE_AT_TARGET

        # Default fallback
        if "còn hiệu lực" in status_name:
            return ValidityStatus.ACTIVE_AT_TARGET

        return ValidityStatus.UNKNOWN
