"""
Unit tests for BM25 Indexing and Persistence.
"""

import shutil
import tempfile
import unittest
from pathlib import Path
from src.indexing.bm25 import BM25Index
from src.schemas.document import LegalChunk, LegalMetadata


class TestBM25Index(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.chunks = [
            LegalChunk(
                chunk_id="C1",
                text="Tội phạm tham nhũng và nhận hối lộ theo quy định của pháp luật hình sự.",
                metadata=LegalMetadata(document_title="Luật Phòng chống tham nhũng")
            ),
            LegalChunk(
                chunk_id="C2",
                text="Quy định về hợp đồng vay tài sản và thế chấp quyền sử dụng đất trong dân sự.",
                metadata=LegalMetadata(document_title="Bộ luật Dân sự")
            ),
            LegalChunk(
                chunk_id="C3",
                text="Quyền và nghĩa vụ của người lao động trong doanh nghiệp theo luật lao động.",
                metadata=LegalMetadata(document_title="Bộ luật Lao động")
            )
        ]
        self.index = BM25Index(algorithm="bm25+")
        self.index.build(self.chunks)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_search_relevance(self):
        results = self.index.search(query="nhận hối lộ tham nhũng", top_k=1)
        self.assertEqual(len(results), 1)
        doc_idx, score = results[0]
        self.assertEqual(self.chunks[doc_idx].chunk_id, "C1")
        self.assertGreater(score, 0.0)

    def test_persistence_save_and_load(self):
        saved_file = self.index.save(output_dir=self.temp_dir, filename="test_bm25.pkl")
        self.assertTrue(Path(saved_file).exists())

        loaded_index = BM25Index()
        loaded_index.load(input_dir=self.temp_dir, filename="test_bm25.pkl")

        self.assertEqual(loaded_index.num_documents, 3)
        results = loaded_index.search(query="lao động doanh nghiệp", top_k=1)
        self.assertEqual(len(results), 1)
        doc_idx, score = results[0]
        self.assertEqual(self.chunks[doc_idx].chunk_id, "C3")


if __name__ == "__main__":
    unittest.main()
