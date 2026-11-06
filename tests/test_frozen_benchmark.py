"""Reference-value and integrity checks for the frozen silver benchmark."""
import hashlib
import importlib.util
import json
import math
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


EVAL = module("evaluate_frozen_benchmark")
FREEZE = module("freeze_benchmark")


class MetricReferenceTests(unittest.TestCase):
    def test_graded_ndcg_and_recall_have_known_values(self):
        values = EVAL.ranking_metrics(["b", "c", "a"], {"a": 2, "b": 1, "c": 0})
        self.assertEqual(values["Recall@3"], 1.0)
        self.assertEqual(values["MRR@5"], 1.0)
        self.assertAlmostEqual(values["NDCG@5"], 2.5 / (3 + 1 / math.log2(3)))

    def test_empty_results_never_receive_retrieval_credit(self):
        values = EVAL.ranking_metrics([], {"a": 2, "b": 1})
        self.assertTrue(all(value == 0.0 for value in values.values()))

    def test_no_positive_denominators_are_null(self):
        values = EVAL.ranking_metrics(["a"], {"a": 0})
        self.assertIsNone(values["Recall@3"])
        self.assertIsNone(values["NDCG@5"])
        self.assertEqual(values["Hit@1"], 0.0)

    def test_first_positive_beyond_cutoff_does_not_improve_mrr(self):
        grades = {str(i): int(i == 6) for i in range(1, 7)}
        self.assertEqual(EVAL.ranking_metrics(list(grades), grades)["MRR@5"], 0.0)


class TemporalReferenceTests(unittest.TestCase):
    def setUp(self):
        self.chunk = {"effect_date": "2025-01-01", "expire_date": None, "effect_status": "Còn hiệu lực"}
        self.target = {"operator": "at", "start": "2026-01-01", "precision": "day"}

    def test_blank_end_needs_explicit_current_status(self):
        self.assertEqual(FREEZE.temporal_judgment(self.chunk, self.target)[0], "valid")
        for status in ("Hết hiệu lực toàn bộ", "", None):
            self.chunk["effect_status"] = status
            self.assertEqual(FREEZE.temporal_judgment(self.chunk, self.target)[0], "unknown")

    def test_partial_validity_inside_document_interval_remains_unknown(self):
        self.chunk["effect_status"] = "Hết hiệu lực một phần"
        self.assertEqual(FREEZE.temporal_judgment(self.chunk, self.target)[0], "unknown")

    def test_expiration_day_is_outside_interval(self):
        self.chunk["expire_date"] = "2026-01-01"
        self.assertEqual(FREEZE.temporal_judgment(self.chunk, self.target)[0], "invalid")

    def test_bad_or_empty_interval_never_becomes_valid(self):
        for start, end in ((None, None), ("2025-02-30", None), ("2025-01-01", "2025-01-01"),
                           ("2025-01-01", "2024-01-01"), ("2025-01-01", "bad")):
            with self.subTest(start=start, end=end):
                self.chunk.update(effect_date=start, expire_date=end)
                self.assertEqual(FREEZE.temporal_judgment(self.chunk, self.target)[0], "unknown")

    def test_multi_event_target_is_not_forced_into_an_instant(self):
        self.target.update(operator="during", start="2026-01-01", end="2027-01-01", precision="year")
        self.assertEqual(FREEZE.temporal_judgment(self.chunk, self.target)[0], "unknown")


class ReleaseIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.rankings = self.root / "rankings.jsonl"
        self.queries = [{"query_id": "q1", "text": "Question 1", "temporal_eligible": True,
            "target_time": {"operator": "at", "start": "2026-01-01", "end": None, "precision": "day"}},
            {"query_id": "q2", "text": "Question 2", "temporal_eligible": False, "target_time": {}}]
        self.pools = [{"query_id": q, "chunk_ids": ["a", "b", "c"]} for q in ("q1", "q2")]
        self.judgments = [{"query_id": q, "chunk_id": cid, "topical_label": grade,
            "temporal_label": temporal, "reviewer_kind": "automated", "human_verified": False,
            "evidence": {"source": "fixture"}}
            for q in ("q1", "q2") for cid, grade, temporal in (("a", 2, "valid"), ("b", 1, "invalid"), ("c", 0, "valid"))]
        self.write_release()
        self.write_rankings([{"query_id": "q1", "ranking": ["b", "a", "c"]},
                             {"query_id": "q2", "ranking": []}])

    def write_release(self):
        for name, rows in (("queries.jsonl", self.queries), ("candidate_pools.jsonl", self.pools),
                            ("judgments.jsonl", self.judgments)):
            FREEZE.write_jsonl(self.root / name, rows)
        FREEZE.write_json(self.root / "manifest.json", {"status": "frozen_silver", "scope": "fixed_candidate_pool",
            "artifacts_sha256": {name: EVAL.sha256(self.root / name)
                for name in ("queries.jsonl", "candidate_pools.jsonl", "judgments.jsonl")}})

    def write_rankings(self, rows):
        FREEZE.write_jsonl(self.rankings, rows)

    def evaluate(self):
        return EVAL.evaluate_release(self.root, self.rankings)

    def test_end_to_end_metrics_expose_denominators_and_truthful_origin(self):
        result = self.evaluate()
        self.assertEqual(result["topical"]["Recall@3"]["n"], 2)
        self.assertEqual(result["temporal"]["Recall@3"]["n"], 1)
        self.assertEqual(result["temporal"]["MRR@5"]["mean"], 0.5)
        self.assertEqual(result["diagnostics"]["ReturnedCoverage@3"]["mean"], 0.5)
        self.assertEqual(result["judgment_origin"], "automated_silver_not_human_gold")

    def test_unknown_negative_stays_unknown_and_excludes_primary_temporal(self):
        self.judgments[2]["temporal_label"] = "unknown"
        self.write_release()
        result = self.evaluate()
        self.assertEqual(result["temporal"]["Recall@3"]["n"], 0)
        self.assertIsNone(result["temporal"]["Recall@3"]["mean"])
        self.assertAlmostEqual(result["diagnostics"]["Unknown@3"]["mean"], 1/3)
        self.assertEqual(result["topical"]["Recall@3"]["n"], 2)

    def test_tampering_is_rejected_before_scoring(self):
        with (self.root / "judgments.jsonl").open("a") as stream:
            stream.write("\n")
        with self.assertRaisesRegex(ValueError, "checksum mismatch"):
            self.evaluate()

    def test_missing_unknown_or_duplicate_query_is_rejected(self):
        cases = [[{"query_id": "q1", "ranking": []}],
                 [{"query_id": "q1", "ranking": []}, {"query_id": "other", "ranking": []}],
                 [{"query_id": "q1", "ranking": []}, {"query_id": "q1", "ranking": []}]]
        for rows in cases:
            with self.subTest(rows=rows):
                self.write_rankings(rows)
                with self.assertRaises(ValueError):
                    self.evaluate()

    def test_repeated_or_out_of_pool_chunk_is_rejected(self):
        for ranking in (["a", "a"], ["missing"]):
            self.write_rankings([{"query_id": "q1", "ranking": ranking}, {"query_id": "q2", "ranking": []}])
            with self.assertRaises(ValueError):
                self.evaluate()

    def test_eligible_temporal_target_must_be_exactly_one_day(self):
        self.queries[0]["target_time"]["operator"] = "during"
        self.write_release()
        with self.assertRaisesRegex(ValueError, "exact single day"):
            self.evaluate()

    def test_missing_judgment_is_rejected(self):
        self.judgments.pop()
        self.write_release()
        with self.assertRaisesRegex(ValueError, "Missing judgments"):
            self.evaluate()

    def test_empty_ranking_has_zero_temporal_credit(self):
        self.write_rankings([{"query_id": "q1", "ranking": []}, {"query_id": "q2", "ranking": []}])
        result = self.evaluate()
        self.assertEqual(result["diagnostics"]["ConfirmedTemporal@3"]["mean"], 0.0)
        self.assertEqual(result["diagnostics"]["ReturnedCoverage@3"]["mean"], 0.0)

    def test_freezer_will_not_overwrite_any_existing_release(self):
        marker = self.root / "keep.txt"
        marker.write_text("keep")
        with self.assertRaises(FileExistsError):
            FREEZE.freeze(self.root / "none", self.root / "none", self.root)
        self.assertEqual(marker.read_text(), "keep")


if __name__ == "__main__":
    unittest.main()
