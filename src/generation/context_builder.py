"""
Legal Context Builder for LLM Generation.
Formats retrieved legal chunks into structured, unambiguous context blocks.
"""

from typing import List
from src.schemas.response import RetrievedDocument


class LegalContextBuilder:
    """
    Context formatter for Vietnamese legal retrieval-augmented generation.
    """

    def build_context(self, retrieved_docs: List[RetrievedDocument]) -> str:
        """
        Format a list of retrieved documents into a clean markdown-like context string.
        """
        if not retrieved_docs:
            return "Không tìm thấy tài liệu liên quan."

        blocks: List[str] = []

        for idx, doc in enumerate(retrieved_docs, start=1):
            metadata = doc.metadata
            header_lines = [f"[TÀI LIỆU {idx}]"]

            # Document Title & Identity
            title = metadata.document_title or "Văn bản pháp luật không rõ tên"
            header_lines.append(f"- Văn bản: {title}")
            if metadata.doc_identity:
                header_lines.append(f"- Số hiệu: {metadata.doc_identity}")

            # Hierarchy / Article / Clause
            hierarchy = doc.metadata.hierarchy_path
            if hierarchy:
                hier_str = " > ".join(hierarchy) if isinstance(hierarchy, list) else str(hierarchy)
                header_lines.append(f"- Vị trí phân cấp: {hier_str}")

            if metadata.article_number is not None:
                art_str = f"- Điều {metadata.article_number}"
                if metadata.article_title:
                    art_str += f" ({metadata.article_title})"
                header_lines.append(art_str)

            if metadata.clause_number is not None:
                header_lines.append(f"- Khoản: {metadata.clause_number}")

            if metadata.point_number:
                header_lines.append(f"- Điểm: {metadata.point_number}")

            # Temporal Validity Info
            if metadata.effect_date:
                header_lines.append(f"- Ngày có hiệu lực: {metadata.effect_date}")
            if metadata.expire_date:
                header_lines.append(f"- Ngày hết hiệu lực: {metadata.expire_date}")
            if metadata.effect_status_name:
                header_lines.append(f"- Trạng thái hiệu lực: {metadata.effect_status_name}")

            # Lead-in text if present
            content_lines = []
            if metadata.lead_in_text:
                content_lines.append(f"[Lời dẫn]: {metadata.lead_in_text}")

            content_lines.append(f"[Nội dung]:\n{doc.text.strip()}")

            full_block = "\n".join(header_lines) + "\n\n" + "\n".join(content_lines)
            blocks.append(full_block)

        return "\n\n" + ("=" * 50) + "\n\n".join(["\n" + b for b in blocks])
