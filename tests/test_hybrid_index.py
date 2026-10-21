"""
Unit tests for DenseVectorIndex and TemporalHybridIndex.
"""

import tempfile
import unittest
from pathlib import Path

from src.indexing.dense_index import DenseVectorIndex
from src.indexing.temporal_hybrid_index import TemporalHybridIndex
from src.schemas.document import LegalChunk, LegalMetadata


class TestHybridIndex(unittest.TestCase):

    def setUp(self):
        self.docs = [
            LegalChunk(
                chunk_id="TEST_001",
                text="Quy định về thời giờ làm việc và nghỉ ngơi của người lao động năm 2012.",
                metadata=LegalMetadata(
                    document_title="Bộ luật Lao động 2012",
                    effect_date="2013-05-01",
                    expire_date="2021-01-01",
                    replaced_by="TEST_002"
                )
            ),
            LegalChunk(
                chunk_id="TEST_002",
                text="Quy định mới về thời giờ làm thêm tối đa 40 giờ trong tháng năm 2019.",
                metadata=LegalMetadata(
                    document_title="Bộ luật Lao động 2019",
                    effect_date="2021-01-01",
                    replaces_chunk_id="TEST_001"
                )
            ),
        ]

    def test_dense_vector_index_persistence(self):
        index = DenseVectorIndex(dim=64)
        index.build(self.docs)
        self.assertTrue(index.is_built)

        hits = index.search("thời giờ làm thêm", top_k=2)
        self.assertEqual(len(hits), 2)

        with tempfile.TemporaryDirectory() as tmpdir:
            saved_file = index.save(tmpdir, "test_dense.pkl")
            self.assertTrue(Path(saved_file).exists())

            loaded_index = DenseVectorIndex(dim=64)
            loaded_index.load(tmpdir, "test_dense.pkl")
            self.assertTrue(loaded_index.is_built)
            self.assertEqual(loaded_index.num_documents, 2)

    def test_temporal_hybrid_index_persistence(self):
        h_index = TemporalHybridIndex()
        h_index.build(self.docs)
        self.assertTrue(h_index.is_built)
        self.assertEqual(len(h_index.temporal_payloads), 2)

        hits = h_index.search_hybrid("làm thêm giờ", top_k=2)
        self.assertEqual(len(hits), 2)

        with tempfile.TemporaryDirectory() as tmpdir:
            h_index.save(tmpdir, prefix="test_h")
            loaded_h = TemporalHybridIndex()
            loaded_h.load(tmpdir, prefix="test_h")
            self.assertTrue(loaded_h.is_built)
            self.assertEqual(loaded_h.num_documents, 2)
            self.assertEqual(loaded_h.temporal_payloads[0]["chunk_id"], "TEST_001")


if __name__ == "__main__":
    unittest.main()
