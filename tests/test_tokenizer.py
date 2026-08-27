"""
Unit tests for Vietnamese Legal Tokenizer.
"""

import unittest
from src.ingestion.tokenizer import VietnameseLegalTokenizer, tokenize


class TestVietnameseLegalTokenizer(unittest.TestCase):

    def setUp(self):
        self.tokenizer = VietnameseLegalTokenizer(expand_abbreviations=True)

    def test_basic_tokenization(self):
        text = "Bộ luật Hình sự năm 2015"
        tokens = self.tokenizer.tokenize(text)
        self.assertIn("bộ", tokens)
        self.assertIn("luật", tokens)
        self.assertIn("hình", tokens)
        self.assertIn("sự", tokens)
        self.assertIn("2015", tokens)

    def test_abbreviation_expansion(self):
        text = "Theo quy định của BLHS và BLDS"
        normalized = self.tokenizer.normalize(text)
        self.assertIn("bộ luật hình sự", normalized)
        self.assertIn("bộ luật dân sự", normalized)

    def test_vietnamese_diacritics_normalization(self):
        # Test combined unicode vs decomposed unicode
        text1 = "Điều 321"
        tokens = self.tokenizer.tokenize(text1)
        self.assertEqual(tokens, ["điều", "321"])


if __name__ == "__main__":
    unittest.main()
