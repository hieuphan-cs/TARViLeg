"""
Pydantic Schemas for Query, Temporal Constraints, and Parsed Query.
"""

from datetime import date
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class TemporalIntent(str, Enum):
    HISTORICAL_POINT = "historical_point"   # Tra cứu tại một mốc thời điểm quá khứ (vd: năm 2017)
    CURRENT_LAW = "current_law"             # Tra cứu luật hiện hành / mới nhất
    TIME_RANGE = "time_range"               # Tra cứu trong một khoảng thời gian
    COMPARISON = "comparison"               # So sánh luật cũ vs luật mới
    UNSPECIFIED = "unspecified"             # Không đề cập thời gian rõ ràng


class TemporalConstraint(BaseModel):
    """
    Extracted temporal metadata from user query.
    """
    intent: TemporalIntent = Field(default=TemporalIntent.UNSPECIFIED)
    target_year: Optional[int] = Field(default=None, description="Năm mục tiêu (e.g. 2015)")
    target_date: Optional[date] = Field(default=None, description="Ngày cụ thể (e.g. 2020-07-01)")
    start_date: Optional[date] = Field(default=None, description="Mốc bắt đầu của khoảng thời gian")
    end_date: Optional[date] = Field(default=None, description="Mốc kết thúc của khoảng thời gian")
    comparison_years: List[int] = Field(default_factory=list, description="Danh sách các năm được so sánh đối chiếu")
    is_relative: bool = Field(default=False, description="Được suy luận từ mốc thời gian tương đối (ví dụ: cách đây 3 năm)")
    raw_temporal_expressions: List[str] = Field(default_factory=list, description="Các từ ngữ thời gian phát hiện trong câu")


class UserQuery(BaseModel):
    """
    Raw input query from user.
    """
    text: str = Field(..., min_length=1, description="Câu hỏi hoặc yêu cầu tra cứu của người dùng")
    top_k: Optional[int] = Field(default=None, ge=1, le=50, description="Số lượng tài liệu muốn truy xuất")
    reference_date: Optional[str] = Field(default=None, description="Ngày tham chiếu tùy chọn (YYYY-MM-DD)")


class ParsedQuery(BaseModel):
    """
    Processed query with extracted search tokens and temporal constraints.
    """
    raw_text: str
    cleaned_text: str
    tokens: List[str] = Field(default_factory=list)
    temporal_constraint: TemporalConstraint = Field(default_factory=TemporalConstraint)
