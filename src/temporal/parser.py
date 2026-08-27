"""
Temporal Query Parser for extracting time constraints, dates, and legal validity intents.
"""

import re
from datetime import date, datetime
from typing import List, Optional, Tuple
from src.schemas.query import TemporalConstraint, TemporalIntent


class TemporalQueryParser:
    """
    Parser to detect and extract temporal expressions from Vietnamese legal queries.
    """

    # Regex Patterns for Vietnamese Temporal Expressions
    DATE_PATTERNS = [
        # DD/MM/YYYY or DD-MM-YYYY
        r"\b(?:ngày\s+)?(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b",
        # YYYY-MM-DD
        r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b",
        # tháng MM năm YYYY
        r"\btháng\s+(\d{1,2})\s+năm\s+(\d{4})\b",
        # năm YYYY (e.g. năm 2015, năm 1999, năm 2024)
        r"\b(?:vào\s+|trong\s+|từ\s+|trước\s+|năm\s+)(\d{4})\b",
        # Standalone 4-digit legal year (e.g. BLHS 2015, Luật Đất đai 2013, BLDS 2005)
        r"\b(?:blhs|blds|bllđ|luật|nghị định)\s+(\d{4})\b"
    ]

    CURRENT_LAW_KEYWORDS = [
        "hiện hành", "hiện nay", "hiện tại", "mới nhất", "mới đây",
        "đang áp dụng", "đang có hiệu lực", "quy định mới", "thời điểm này"
    ]

    COMPARISON_KEYWORDS = [
        "so với", "khác gì", "thay đổi gì", "điểm mới", "so sánh"
    ]

    HISTORICAL_KEYWORDS = [
        "trước đây", "thời điểm", "vào năm", "xảy ra năm", "thực hiện năm", "hồi năm"
    ]

    def parse(self, query: str) -> TemporalConstraint:
        """
        Parse a user query and construct a structured TemporalConstraint.
        """
        query_lower = query.lower()
        raw_expressions: List[str] = []
        target_year: Optional[int] = None
        target_date: Optional[date] = None
        intent = TemporalIntent.UNSPECIFIED

        # 1. Detect Comparison Intent
        for kw in self.COMPARISON_KEYWORDS:
            if kw in query_lower:
                intent = TemporalIntent.COMPARISON
                raw_expressions.append(kw)
                break

        # 2. Detect Current Law Intent
        for kw in self.CURRENT_LAW_KEYWORDS:
            if kw in query_lower:
                if intent != TemporalIntent.COMPARISON:
                    intent = TemporalIntent.CURRENT_LAW
                raw_expressions.append(kw)
                break

        # 3. Detect Full Date: DD/MM/YYYY or DD-MM-YYYY
        full_date_match = re.search(r"\b(?:ngày\s+)?(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b", query_lower)
        if full_date_match:
            day, month, year = map(int, full_date_match.groups())
            try:
                target_date = date(year, month, day)
                target_year = year
                raw_expressions.append(full_date_match.group(0))
                if intent == TemporalIntent.UNSPECIFIED:
                    intent = TemporalIntent.HISTORICAL_POINT
            except ValueError:
                pass

        # 4. Detect "tháng MM năm YYYY"
        if not target_date:
            month_year_match = re.search(r"\btháng\s+(\d{1,2})\s+năm\s+(\d{4})\b", query_lower)
            if month_year_match:
                month, year = map(int, month_year_match.groups())
                try:
                    target_date = date(year, month, 1)
                    target_year = year
                    raw_expressions.append(month_year_match.group(0))
                    if intent == TemporalIntent.UNSPECIFIED:
                        intent = TemporalIntent.HISTORICAL_POINT
                except ValueError:
                    pass

        # 5. Detect Year (năm YYYY or legal year: BLHS 2015, Luật 2013)
        if not target_year:
            year_match = re.search(r"\b(?:vào\s+|trong\s+|từ\s+|trước\s+|năm\s+)(\d{4})\b", query_lower)
            if year_match:
                year_val = int(year_match.group(1))
                if 1945 <= year_val <= 2050:
                    target_year = year_val
                    raw_expressions.append(year_match.group(0))
                    if intent == TemporalIntent.UNSPECIFIED:
                        intent = TemporalIntent.HISTORICAL_POINT

        if not target_year:
            legal_year_match = re.search(r"\b(?:blhs|blds|bllđ|luật|nghị định)\s+(\d{4})\b", query_lower)
            if legal_year_match:
                year_val = int(legal_year_match.group(1))
                if 1945 <= year_val <= 2050:
                    target_year = year_val
                    raw_expressions.append(legal_year_match.group(0))
                    if intent == TemporalIntent.UNSPECIFIED:
                        intent = TemporalIntent.HISTORICAL_POINT

        # Default fallback if explicit historical keywords found
        if intent == TemporalIntent.UNSPECIFIED:
            for kw in self.HISTORICAL_KEYWORDS:
                if kw in query_lower:
                    intent = TemporalIntent.HISTORICAL_POINT
                    raw_expressions.append(kw)
                    break

        return TemporalConstraint(
            intent=intent,
            target_year=target_year,
            target_date=target_date,
            raw_temporal_expressions=raw_expressions
        )
