"""
Advanced Temporal Query Parser for Vietnamese Legal Queries.
Extracts absolute dates, relative temporal expressions, legal years, and comparison intents.
"""

import re
from datetime import date, datetime
from typing import List, Optional, Tuple
from src.schemas.query import TemporalConstraint, TemporalIntent


class TemporalQueryParser:
    """
    Parser to detect and extract temporal expressions from Vietnamese legal queries.
    Supports absolute dates, relative expressions (cách đây X năm), and multi-year comparisons.
    """

    DATE_PATTERNS = [
        # DD/MM/YYYY or DD-MM-YYYY
        r"\b(?:ngày\s+)?(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b",
        # YYYY-MM-DD
        r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b",
        # tháng MM năm YYYY
        r"\btháng\s+(\d{1,2})\s+năm\s+(\d{4})\b",
        # năm YYYY (e.g. năm 2015, năm 1999, năm 2024)
        r"\b(?:vào\s+|trong\s+|từ\s+|trước\s+|năm\s+)(\d{4})\b",
        # Standalone legal years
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

    # Specific historical events mapped to anchor years
    EVENT_YEAR_MAP = {
        "covid": 2021,
        "giãn cách xã hội": 2021,
        "dịch bệnh": 2021,
        "sáp nhập hà tây": 2008
    }

    def __init__(self, reference_year: Optional[int] = None):
        self.reference_year = reference_year or date.today().year

    def parse(self, query: str) -> TemporalConstraint:
        """
        Parse a user query and construct a structured TemporalConstraint.
        """
        query_lower = query.lower()
        raw_expressions: List[str] = []
        target_year: Optional[int] = None
        target_date: Optional[date] = None
        comparison_years: List[int] = []
        is_relative = False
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

        # 3. Detect Relative Temporal Expressions (e.g., "cách đây 3 năm", "năm ngoái")
        rel_match = re.search(r"\bcách\s+đây\s+(\d+)\s+năm\b", query_lower)
        if rel_match:
            years_ago = int(rel_match.group(1))
            target_year = self.reference_year - years_ago
            target_date = date(target_year, 6, 1)
            is_relative = True
            raw_expressions.append(rel_match.group(0))
            if intent == TemporalIntent.UNSPECIFIED:
                intent = TemporalIntent.HISTORICAL_POINT

        if not target_year and "năm ngoái" in query_lower:
            target_year = self.reference_year - 1
            target_date = date(target_year, 6, 1)
            is_relative = True
            raw_expressions.append("năm ngoái")
            if intent == TemporalIntent.UNSPECIFIED:
                intent = TemporalIntent.HISTORICAL_POINT

        # 4. Detect Event-based Implicit Time (e.g. Covid-19 -> 2021)
        if not target_year:
            for event_name, mapped_year in self.EVENT_YEAR_MAP.items():
                if event_name in query_lower:
                    target_year = mapped_year
                    target_date = date(mapped_year, 6, 1)
                    raw_expressions.append(event_name)
                    if intent == TemporalIntent.UNSPECIFIED:
                        intent = TemporalIntent.HISTORICAL_POINT
                    break

        # 5. Detect Full Date: DD/MM/YYYY or DD-MM-YYYY
        if not target_date:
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

        # 6. Detect "tháng MM năm YYYY"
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

        # 7. Collect All 4-digit Years for Multi-Era Comparisons
        all_years = re.findall(r"\b(19\d\d|20\d\d)\b", query_lower)
        parsed_years = [int(y) for y in all_years if 1945 <= int(y) <= 2050]
        if len(parsed_years) >= 2:
            comparison_years = sorted(list(set(parsed_years)))
            intent = TemporalIntent.COMPARISON

        # 8. Single Year Fallback
        if not target_year and parsed_years:
            target_year = parsed_years[0]
            if intent == TemporalIntent.UNSPECIFIED:
                intent = TemporalIntent.HISTORICAL_POINT

        # 9. General Historical Keywords Fallback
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
            comparison_years=comparison_years,
            is_relative=is_relative,
            raw_temporal_expressions=raw_expressions
        )
