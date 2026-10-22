from __future__ import annotations

from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class TimeExpression(BaseModel):
    text: str = Field(description="Chép nguyên văn chuỗi thời gian từ câu hỏi")
    kind: Literal["absolute", "relative", "other"] = Field(
        description="Phân loại: absolute (lịch cụ thể), relative (tương đối theo thời điểm hỏi), other (thời lượng, tuổi)"
    )
    role: Literal["event", "query_context", "other"] = Field(
        description="Vai trò: event (gắn sự việc), query_context (thời điểm hỏi), other (khác)"
    )


class EventTime(BaseModel):
    has_event_time: bool = Field(description="True nếu câu hỏi có sự kiện pháp lý cụ thể trong quá khứ")
    event_expression: Optional[str] = Field(None, description="Nguyên văn biểu thức thời gian của sự kiện trọng tâm")
    time: Optional[str] = Field(None, description="Mốc thời gian neo dạng dd/mm/yyyy, mm/yyyy hoặc yyyy")
    operator: Optional[Literal["exact", "before", "after", "between"]] = Field(
        None, description="Toán tử quan hệ thời gian của sự kiện so với mốc neo"
    )


class ExtractOutput(BaseModel):
    time_expressions: List[TimeExpression] = Field(default_factory=list, description="Mọi biểu thức thời gian trong câu hỏi")
    query_time: Optional[str] = Field(None, description="Thời điểm đặt câu hỏi (yyyy, mm/yyyy, dd/mm/yyyy hoặc null)")
    event_time: EventTime = Field(description="Thông tin mốc thời gian của sự kiện pháp lý trọng tâm")
    insert_time_type: Literal["event_time", "query_time"] = Field(
        description="Áp dụng luật theo thời điểm sự kiện quá khứ hay thời điểm hỏi hiện tại"
    )
    insert_time: Optional[str] = Field(None, description="Mốc thời gian quyết định để so khớp luật (hoặc null)")
    rationale: str = Field(description="Giải thích ngắn gọn 1-3 câu căn cứ lựa chọn")
