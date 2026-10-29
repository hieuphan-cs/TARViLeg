"""Tests for flat and nested legal corpus loading."""

import json
import tempfile
import unittest
from pathlib import Path

from src.ingestion.loader import LegalDocumentLoader


class TestLegalDocumentLoader(unittest.TestCase):

    def test_load_nested_document_chunks(self):
        payload = [{
            "document_id": "doc-1",
            "document_title": "Văn bản thử nghiệm",
            "doc_identity": "01/2024/TT-BCT",
            "effect_date": "2024-01-01",
            "effect_status": "Còn hiệu lực",
            "chunks": [{
                "chunk_id": "doc-1-a1",
                "node_type": "article",
                "hierarchy_path": ["Điều 1"],
                "text": "Nội dung Điều 1."
            }]
        }]

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "nested.json"
            path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            chunks = LegalDocumentLoader().load_json(path)

        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0].chunk_id, "doc-1-a1")
        self.assertEqual(chunks[0].metadata.doc_identity, "01/2024/TT-BCT")
        self.assertEqual(chunks[0].metadata.effect_status_name, "Còn hiệu lực")


if __name__ == "__main__":
    unittest.main()
