"""
Legal Parser & Retrieval Text Enrichment Engine for Vietnamese Legal Documents.
"""

from typing import List
from src.schemas.document import LegalChunk


class LegalDocumentParser:
    """
    Parser for enriching legal chunks with structural context, lead-in texts, and hierarchy.
    """

    @staticmethod
    def build_retrieval_text(chunk: LegalChunk) -> str:
        """
        Synthesize hierarchical context, legal metadata, and body text
        into an optimal text representation for lexical (BM25) and dense retrieval.
        """
        metadata = chunk.metadata
        parts: List[str] = []

        # 1. Document Title & Identity
        if metadata.document_title:
            parts.append(metadata.document_title)
        if metadata.doc_identity:
            parts.append(f"Số hiệu: {metadata.doc_identity}")

        # 2. Hierarchy Path (Phần, Chương, Mục)
        if metadata.hierarchy_path:
            if isinstance(metadata.hierarchy_path, list):
                parts.extend([str(p) for p in metadata.hierarchy_path if str(p).strip()])
            else:
                parts.append(str(metadata.hierarchy_path))

        # 3. Article number & Article Title
        article_info = []
        if metadata.article_number is not None:
            article_info.append(f"Điều {metadata.article_number}")
        if metadata.article_title:
            article_info.append(str(metadata.article_title))
        if article_info:
            parts.append(" - ".join(article_info))

        # 4. Clause number
        if metadata.clause_number is not None:
            parts.append(f"Khoản {metadata.clause_number}")

        # 5. Lead-in Text (e.g., Lời dẫn của Điều/Khoản)
        if metadata.lead_in_text:
            parts.append(str(metadata.lead_in_text))

        # 6. Primary Body Text
        if chunk.text:
            parts.append(chunk.text)

        # 7. Temporal Keywords (helps BM25 match explicit queries about validity / year)
        temporal_parts = []
        if metadata.effect_date:
            temporal_parts.append(f"Hiệu lực từ {metadata.effect_date}")
        if metadata.effect_status_name:
            temporal_parts.append(metadata.effect_status_name)
        if temporal_parts:
            parts.append(" | ".join(temporal_parts))

        return "\n".join(parts)

    def prepare_chunks(self, raw_chunks: List[LegalChunk]) -> List[LegalChunk]:
        """
        Process a list of chunks, enriching their retrieval_text if not already present.
        """
        prepared: List[LegalChunk] = []
        for chunk in raw_chunks:
            if not chunk.retrieval_text:
                chunk.retrieval_text = self.build_retrieval_text(chunk)
            prepared.append(chunk)
        return prepared
