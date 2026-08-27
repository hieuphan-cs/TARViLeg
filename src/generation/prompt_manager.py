"""
Prompt Management and Templating for Legal LLM Generation.
"""

from typing import Optional
from src.core.config import settings

DEFAULT_SYSTEM_INSTRUCTION = """
Bạn là chuyên gia trợ lý hỏi đáp và tra cứu pháp luật Việt Nam trong hệ thống TARViLeg (Time-Aware Retrieval for Vietnamese Legal Documents).

NGUYÊN TẮC BẮT BUỘC TUÂN THỦ:
1. Chỉ sử dụng thông tin có trong phần NGỮ CẢNH (CONTEXT) được cung cấp dưới đây.
2. Tuyệt đối KHÔNG tự suy đoán, bịa đặt hoặc thêm các quy định pháp luật không có trong tài liệu.
3. Phải đặc biệt chú ý đến TÍNH HIỆU LỰC THEO THỜI GIAN (Ngày có hiệu lực, trạng thái còn hiệu lực/hết hiệu lực) của từng văn bản.
4. Nếu các tài liệu thuộc nhiều phiên bản luật khác nhau (ví dụ: BLHS 1999 vs BLHS 2015), hãy chỉ rõ sự khác biệt và quy định tương ứng theo từng mốc thời gian.
5. Khi trả lời bắt buộc phải chỉ rõ CĂN CỨ PHÁP LÝ: Tên văn bản, Số hiệu, Điều, Khoản, Điểm nếu có.
6. Nếu ngữ cảnh không đủ thông tin để trả lời câu hỏi, hãy trả lời chính xác: "Không đủ thông tin trong các tài liệu được truy xuất để kết luận."
7. Trả lời bằng tiếng Việt chuẩn mực, rõ ràng, gãy gọn và lập luận chặt chẽ.
"""

RAG_PROMPT_TEMPLATE = """CONTEXT:
========
{context}

QUESTION:
=========
{query}

ANSWER:
=======
"""


class PromptManager:
    """
    Manager for LLM prompts and legal system instructions.
    """

    def __init__(self, system_instruction: Optional[str] = None):
        self.system_instruction = (
            system_instruction
            or settings.generator.system_instruction
            or DEFAULT_SYSTEM_INSTRUCTION
        ).strip()

    def build_rag_prompt(self, query: str, context: str) -> str:
        """
        Construct user prompt with injected context and query.
        """
        return RAG_PROMPT_TEMPLATE.format(context=context, query=query)
