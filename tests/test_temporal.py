"""
Unit tests for Temporal Query Parser, Validity Checker, and Scorer.
"""

import unittest
from datetime import date
from src.schemas.document import LegalMetadata
from src.schemas.query import TemporalIntent
from src.temporal.parser import TemporalQueryParser
from src.temporal.scorer import TemporalScorer
from src.temporal.validity import LegalValidityChecker, ValidityStatus


class TestTemporalEngine(unittest.TestCase):

    def setUp(self):
        self.parser = TemporalQueryParser()
        self.checker = LegalValidityChecker()
        self.scorer = TemporalScorer(validity_checker=self.checker)

    def test_parse_year(self):
        query = "Hành vi trộm cắp xảy ra vào năm 2016 thì xử lý thế nào?"
        constraint = self.parser.parse(query)
        self.assertEqual(constraint.target_year, 2016)
        self.assertEqual(constraint.intent, TemporalIntent.HISTORICAL_POINT)

    def test_parse_current_law_intent(self):
        query = "Quy định hiện hành về tội đánh bạc theo luật mới nhất?"
        constraint = self.parser.parse(query)
        self.assertEqual(constraint.intent, TemporalIntent.CURRENT_LAW)

    def test_parse_full_date(self):
        query = "Vụ việc xảy ra ngày 15/06/2017 có bị áp dụng luật mới không?"
        constraint = self.parser.parse(query)
        self.assertEqual(constraint.target_date, date(2017, 6, 15))
        self.assertEqual(constraint.target_year, 2017)

    def test_validity_checker(self):
        # BLHS 1999: in effect 2000-07-01 to 2018-01-01
        meta_1999 = LegalMetadata(
            document_title="BLHS 1999",
            effect_date="2000-07-01",
            expire_date="2018-01-01",
            effect_status_name="Hết hiệu lực"
        )
        
        # BLHS 2015: in effect from 2018-01-01 onwards
        meta_2015 = LegalMetadata(
            document_title="BLHS 2015",
            effect_date="2018-01-01",
            expire_date=None,
            effect_status_name="Còn hiệu lực"
        )

        # Query in 2016
        status_1999_in_2016 = self.checker.check_validity_at_point(meta_1999, target_year=2016)
        status_2015_in_2016 = self.checker.check_validity_at_point(meta_2015, target_year=2016)

        self.assertEqual(status_1999_in_2016, ValidityStatus.ACTIVE_AT_TARGET)
        self.assertEqual(status_2015_in_2016, ValidityStatus.FUTURE_AT_TARGET)

        # Query in 2024
        status_1999_in_2024 = self.checker.check_validity_at_point(meta_1999, target_year=2024)
        status_2015_in_2024 = self.checker.check_validity_at_point(meta_2015, target_year=2024)

        self.assertEqual(status_1999_in_2024, ValidityStatus.EXPIRED_AT_TARGET)
        self.assertEqual(status_2015_in_2024, ValidityStatus.ACTIVE_AT_TARGET)

    def test_temporal_scoring_boost(self):
        meta_1999 = LegalMetadata(effect_date="2000-07-01", expire_date="2018-01-01")
        meta_2015 = LegalMetadata(effect_date="2018-01-01", expire_date=None)

        constraint_2016 = self.parser.parse("năm 2016")
        score_1999 = self.scorer.score_document(meta_1999, constraint_2016)
        score_2015 = self.scorer.score_document(meta_2015, constraint_2016)

        # In 2016, 1999 law should score much higher than 2015 law
        self.assertGreater(score_1999, score_2015)


if __name__ == "__main__":
    unittest.main()
