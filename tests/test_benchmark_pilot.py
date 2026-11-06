"""Checks that uncertain temporal metadata never becomes confirmed validity."""
import importlib.util
import csv
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "prepare_benchmark_pilot", Path(__file__).resolve().parents[1] / "scripts/prepare_benchmark_pilot.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class TemporalDiagnosticTests(unittest.TestCase):
    def test_effective_day_included_and_expiration_day_excluded(self):
        self.assertEqual(MODULE.interval_check("2025-01-01", "2025-01-01", "2026-01-01")["status"],
                         "compatible_under_metadata")
        self.assertEqual(MODULE.interval_check("2026-01-01", "2025-01-01", "2026-01-01")["status"], "expired")

    def test_missing_target_or_start_is_unknown(self):
        for values in [(None, "2025-01-01", None), ("2026-01-01", None, None)]:
            with self.subTest(values=values):
                self.assertEqual(MODULE.interval_check(*values)["status"], "unknown")

    def test_expired_status_without_end_is_not_open_ended_validity(self):
        self.assertEqual(MODULE.interval_check("2026-01-01", "2021-10-15", None,
                                              "Hết hiệu lực toàn bộ")["status"], "unknown")

    def test_open_end_and_partial_validity_remain_flagged(self):
        result = MODULE.interval_check("2026-01-01", "2025-01-01", None, "Hết hiệu lực một phần")
        self.assertIn("open_end_assumption_unverified", result["flags"])
        self.assertIn("partial_validity_requires_provision_review", result["flags"])

    def test_empty_and_reversed_intervals_are_flagged(self):
        for end in ("2025-01-01", "2024-12-31"):
            self.assertEqual(MODULE.interval_check("2026-01-01", "2025-01-01", end)["status"], "invalid_metadata")

    def test_bad_dates_are_not_silently_interpreted_as_missing_bounds(self):
        self.assertEqual(MODULE.interval_check("2026-01-01", "2025-02-30", None)["status"], "unknown")
        self.assertEqual(MODULE.interval_check("2026-01-01", "2025-01-01", "bad-date")["status"], "unknown")

    def test_future_start(self):
        self.assertEqual(MODULE.interval_check("2024-12-31", "2025-01-01", None)["status"], "not_yet_effective")


class PreservationTests(unittest.TestCase):
    def test_refuses_overwrite_before_reading_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            marker = root / "human_review.txt"
            marker.write_text("keep my review", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                MODULE.prepare(root / "missing-corpus", root / "missing-input", root)
            self.assertEqual(marker.read_text(encoding="utf-8"), "keep my review")

    def test_duplicate_pair_is_rejected(self):
        rows = [{"query_id": "q", "chunk_id": "c"}] * 2
        with self.assertRaises(ValueError):
            MODULE.unique_map(rows, lambda x: (x["query_id"], x["chunk_id"]), "qrels")


class ReviewPresentationTests(unittest.TestCase):
    def test_partial_validity_is_visible_in_a_separate_priority_group(self):
        row = {"source_auto_topical_label": 2, "diagnostic_interval_check": {
            "status": "compatible_under_metadata", "flags": ["partial_validity_requires_provision_review"]}}
        groups = MODULE.priority_groups([row])
        self.assertEqual(groups["positive_interval"], [])
        self.assertEqual(groups["positive_provision"], [row])
        self.assertEqual(groups["positive_any_warning"], [row])

    def test_blind_view_omits_machine_and_answer_fields(self):
        query = {"query_id": "q", "text": "Question text", "source_published_at": "2026-01-01",
                 "source_answer": "SECRET_ANSWER", "source_target_date": "SECRET_TARGET"}
        pair = {"query_id": "q", "chunk_id": "c", "machine_label": "SECRET_LABEL"}
        chunk = {"chunk_id": "c", "text": "Passage text", "source_answer": "SECRET_ANSWER",
                 "dense_score": "SECRET_SCORE"}
        view = MODULE.render_blind_review([query], [pair], {"c": chunk})
        self.assertIn("Question text", view)
        self.assertIn("Passage text", view)
        self.assertNotIn("SECRET_", view)


class PreparationIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "source"
        self.source.mkdir()
        self.corpus = self.root / "corpus.json"
        self.output = self.root / "prepared"
        chunks = [{"chunk_id": f"c{i}", "text": f"Passage {i}"} for i in range(1, 5)]
        doc = {"document_id": "doc", "doc_identity": "D", "effect_date": "2025-01-01",
               "expire_date": None, "effect_status": "Còn hiệu lực", "chunks": chunks}
        self.corpus.write_text(json.dumps([doc]), encoding="utf-8")
        queries, topics, self.annotations, self.qrels, self.provenance = [], [], [], [], []
        for n in (1, 2):
            qid, question = f"q{n}", f"Question {n}"
            queries.append({"_id": qid, "text": question, "metadata": {"target_date": "2026-01-01"}})
            topics.append({"query_id": qid, "qa_id": qid, "question": question, "category": "test",
                "source_qa_index": n, "url": "https://example.test/qa", "published_at": "2026-01-01T12:00:00+07:00",
                "answer": "SECRET_ANSWER", "cited_identities": ["D"]})
            for i in (2*n-1, 2*n):
                cid = f"c{i}"
                self.annotations.append({"query_id": qid, "chunk_id": cid, "label_0_1_2": "2",
                    "chunk_text": f"Passage {i}", "question": question, "effect_date": "2025-01-01",
                    "expire_date": "", "effect_status": "Còn hiệu lực", "doc_identity": "D",
                    "target_time": "2026-01-01", "temporal_auto_suggestion": "Hợp lệ theo ngày"})
                self.qrels.append({"query-id": qid, "corpus-id": cid, "score": "2"})
                self.provenance.append({"query_id": qid, "chunk_id": cid, "document_id": "doc"})
        MODULE.write_jsonl(self.source / "queries_30.jsonl", queries)
        MODULE.write_json(self.source / "selected_topics.json", topics)
        digest = hashlib.sha256()
        for c in chunks:
            digest.update(c["chunk_id"].encode() + b"\0")
            digest.update(c["text"].encode() + b"\n")
        MODULE.write_json(self.source / "manifest.json", {"candidate_chunk_count": 4,
            "corpus_fingerprint_sha256": digest.hexdigest(), "pair_count": 4, "topic_count": 2, "pairs_per_topic": 2})
        self.save_pairs()

    def save_pairs(self):
        for name, rows, delimiter in [("annotation_300_labeled.csv", self.annotations, ","),
                                       ("qrels_test.tsv", self.qrels, "\t")]:
            with (self.source / name).open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter=delimiter)
                writer.writeheader()
                writer.writerows(rows)
        MODULE.write_json(self.source / "pool_provenance.json", self.provenance)

    def test_preparation_preserves_pending_labels_and_snapshot_integrity(self):
        before = MODULE.sha256(self.corpus)
        summary = MODULE.prepare(self.corpus, self.source, self.output)
        self.assertEqual((summary["queries"], summary["judged_pairs_suggested"]), (2, 4))
        self.assertFalse(summary["ready_for_final_evaluation"])
        self.assertEqual(before, MODULE.sha256(self.corpus))
        manifest = json.loads((self.output / "manifest.json").read_text())
        self.assertEqual(MODULE.sha256(self.output / manifest["generator_snapshot"]), manifest["generator_sha256"])
        for name, expected in manifest["prepared_artifacts_sha256"].items():
            self.assertEqual(MODULE.sha256(self.output / name), expected, name)
        self.assertNotIn("SECRET_ANSWER", (self.output / "REVIEW_BLIND.md").read_text())
        for r in MODULE.read_jsonl(self.output / "review_pairs.jsonl"):
            self.assertEqual(r["review_status"], "pending")
            self.assertIsNone(r["topical_label"])

    def test_rejects_pair_text_change_even_when_ids_match(self):
        self.annotations[0]["chunk_text"] = "Changed passage"
        self.save_pairs()
        with self.assertRaisesRegex(ValueError, "text mismatch"):
            MODULE.prepare(self.corpus, self.source, self.output)
        self.assertFalse(self.output.exists())

    def test_rejects_provenance_document_mismatch(self):
        self.provenance[0]["document_id"] = "other"
        self.save_pairs()
        with self.assertRaisesRegex(ValueError, "Provenance document mismatch"):
            MODULE.prepare(self.corpus, self.source, self.output)

    def test_rejects_unbalanced_pools_with_same_total_pair_count(self):
        self.annotations[-1]["query_id"] = "q1"
        self.annotations[-1]["question"] = "Question 1"
        self.qrels[-1]["query-id"] = "q1"
        self.provenance[-1]["query_id"] = "q1"
        self.save_pairs()
        with self.assertRaisesRegex(ValueError, "Per-query pool sizes"):
            MODULE.prepare(self.corpus, self.source, self.output)


if __name__ == "__main__":
    unittest.main()
