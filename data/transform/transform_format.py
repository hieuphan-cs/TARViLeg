from __future__ import annotations

from typing import List, Literal
from pydantic import BaseModel, Field

Technique = Literal[
    "paraphrase",
    "structural_rewriting",
    "fact_reordering",
    "question_reformulation",
    "perspective_transformation",
]


class TransformOutput(BaseModel):
    transformed_query: str = Field(description="Câu hỏi đã được viết lại, bảo toàn đầy đủ ý nghĩa và các mốc thời gian")
    techniques_applied: List[Technique] = Field(description="Danh sách các kỹ thuật viết lại đã sử dụng")
    notes: str = Field(description="Ghi chú ngắn về các thay đổi chính")
