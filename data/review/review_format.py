from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field


class Criterion(BaseModel):
    passed: bool = Field(description="True nếu đạt tiêu chí, False nếu không đạt")
    reason: str = Field(description="Lý do chi tiết")


class ReviewOutput(BaseModel):
    time_extraction_correct: Criterion
    insert_time_correct: Criterion
    query_date_plausible: Criterion
    meaning_preserved: Criterion
    time_preserved: Criterion
    leakage_reduced: Criterion
    fluency: Criterion
    verdict: Literal["yes", "no"] = Field(description="yes nếu tất cả tiêu chí đạt, ngược lại no")
    feedback_extract: str = Field(description="Góp ý cụ thể nếu phần extract chưa chuẩn")
    feedback_transform: str = Field(description="Góp ý cụ thể nếu phần transform chưa đạt")
