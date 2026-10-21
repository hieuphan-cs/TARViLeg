"""
Pydantic Schemas for Legal Documents, Articles, Clauses, and Chunks.
"""

from enum import Enum
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field


class ChunkNodeType(str, Enum):
    DOCUMENT = "document"
    PART = "part"           # Phần
    CHAPTER = "chapter"     # Chương
    SECTION = "section"     # Mục
    SUBSECTION = "subsection" # Tiểu mục
    ARTICLE = "article"     # Điều
    CLAUSE = "clause"       # Khoản
    POINT = "point"         # Điểm
    OTHER = "other"


class LegalMetadata(BaseModel):
    """
    Standardized Legal Metadata model matching Vietnamese legal structure.
    """
    document_title: Optional[str] = Field(default=None, description="Tên đầy đủ của văn bản luật")
    doc_identity: Optional[str] = Field(default=None, description="Số hiệu văn bản (e.g. 100/2015/QH13)")
    document_type: Optional[str] = Field(default=None, description="Loại văn bản: Luật, Nghị định, Thông tư...")
    issuing_authority: Optional[str] = Field(default=None, description="Cơ quan ban hành")
    
    # Hierarchy
    part_number: Optional[Union[str, int]] = Field(default=None, description="Phần")
    chapter_number: Optional[Union[str, int]] = Field(default=None, description="Chương")
    section_number: Optional[Union[str, int]] = Field(default=None, description="Mục")
    article_number: Optional[Union[str, int]] = Field(default=None, description="Số thứ tự Điều")
    article_title: Optional[str] = Field(default=None, description="Tiêu đề của Điều luật")
    clause_number: Optional[Union[str, int]] = Field(default=None, description="Số thứ tự Khoản")
    point_number: Optional[str] = Field(default=None, description="Ký hiệu Điểm (a, b, c...)")
    
    hierarchy_path: Optional[Union[List[str], str]] = Field(default=None, description="Đường dẫn phân cấp đầy đủ")
    lead_in_text: Optional[str] = Field(default=None, description="Lời dẫn của Điều/Khoản cha")
    
    # Temporal Metadata
    issue_date: Optional[str] = Field(default=None, description="Ngày ban hành (YYYY-MM-DD hoặc DD/MM/YYYY)")
    effect_date: Optional[str] = Field(default=None, description="Ngày có hiệu lực")
    expire_date: Optional[str] = Field(default=None, description="Ngày hết hiệu lực (nếu có)")
    effect_status_name: Optional[str] = Field(default=None, description="Còn hiệu lực, Hết hiệu lực, Hết hiệu lực một phần...")
    # Lineage & Relationships
    amended_by: Optional[List[str]] = Field(default=None, description="Danh sách văn bản sửa đổi, bổ sung")
    replaced_by: Optional[str] = Field(default=None, description="Văn bản thay thế")
    replaces_chunk_id: Optional[str] = Field(default=None, description="ID của điều luật/chunk mà điều này thay thế")
    superseded_by_chunk_id: Optional[str] = Field(default=None, description="ID của điều luật/chunk thay thế điều này")
    guided_statute: Optional[str] = Field(default=None, description="Số hiệu luật mà văn bản dưới luật này hướng dẫn")

    class Config:
        extra = "allow"


class LegalChunk(BaseModel):
    """
    A single granular chunk used in legal retrieval.
    """
    chunk_id: Optional[Union[str, int]] = Field(default=None, description="Unique chunk identifier")
    node_type: Optional[str] = Field(default="article", description="Node type: article, clause, point...")
    text: str = Field(..., description="Nội dung văn bản chính")
    metadata: LegalMetadata = Field(default_factory=LegalMetadata, description="Metadata kèm theo chunk")
    retrieval_text: Optional[str] = Field(default=None, description="Văn bản mở rộng dùng riêng cho BM25/Vector Search")

    def get_hierarchy_string(self) -> str:
        """Return formatted hierarchy path string."""
        if not self.metadata.hierarchy_path:
            return ""
        if isinstance(self.metadata.hierarchy_path, list):
            return " > ".join(str(p) for p in self.metadata.hierarchy_path)
        return str(self.metadata.hierarchy_path)


class LegalDocument(BaseModel):
    """
    Root legal document containing multiple chunks or articles.
    """
    document_id: str
    title: str
    doc_identity: Optional[str] = None
    chunks: List[LegalChunk] = Field(default_factory=list)
