"""
Unit tests for End-to-End Time-Aware Retrieval.
"""

import unittest
from src.indexing.bm25 import BM25Index
from src.retrieval.temporal_retriever import TemporalRetriever
from src.schemas.document import LegalChunk, LegalMetadata


class TestTimeAwareRetrieval(unittest.TestCase):

    def setUp(self):
        # 2 versions of the same article (Old 1999 vs New 2015)
        self.doc_1999 = LegalChunk(
            chunk_id="BLHS_1999_D248",
            text="Người nào đánh bạc trái phép từ hai triệu đồng đến dưới năm mươi triệu đồng thì bị phạt tiền từ 5 triệu đến 50 triệu.",
            metadata=LegalMetadata(
                document_title="Bộ luật Hình sự 1999",
                article_number=248,
                article_title="Tội đánh bạc",
                effect_date="2000-07-01",
                expire_date="2018-01-01",
                effect_status_name="Hết hiệu lực"
            )
        )
        self.doc_2015 = LegalChunk(
            chunk_id="BLHS_2015_D321",
            text="Người nào đánh bạc trái phép từ 5.000.000 đồng đến dưới 50.000.000 đồng thì bị phạt tiền từ 20.000.000 đồng đến 100.000.000 đồng.",
            metadata=LegalMetadata(
                document_title="Bộ luật Hình sự 2015",
                article_number=321,
                article_title="Tội đánh bạc",
                effect_date="2018-01-01",
                expire_date=None,
                effect_status_name="Còn hiệu lực"
            )
        )
        self.documents = [self.doc_1999, self.doc_2015]

        self.index = BM25Index()
        self.index.build(self.documents)

        self.retriever = TemporalRetriever(index=self.index, documents=self.documents)

    def test_retrieve_for_year_2016_ranks_1999_first(self):
        query = "Hành vi đánh bạc vào năm 2016 bị xử phạt thế nào?"
        result = self.retriever.retrieve(query=query, top_k=2)

        self.assertEqual(len(result.documents), 2)
        # Top 1 must be the 1999 law because in 2016 the 2015 law was not yet in effect
        self.assertEqual(result.documents[0].chunk_id, "BLHS_1999_D248")

    def test_retrieve_for_current_law_ranks_2015_first(self):
        query = "Quy định hiện hành mới nhất về mức phạt tội đánh bạc?"
        result = self.retriever.retrieve(query=query, top_k=2)

        self.assertEqual(len(result.documents), 2)
        # Top 1 must be the 2015 law because it is currently active
        self.assertEqual(result.documents[0].chunk_id, "BLHS_2015_D321")


if __name__ == "__main__":
    unittest.main()
