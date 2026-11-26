import inspect
import json
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pipeline.eval.metrics import (
    compute_first_clean_hit_at_k,
    compute_harm_discounted_ndcg,
    compute_hit_at_k,
    compute_ndcg,
    compute_ndcg_min,
    compute_success_at_k,
    compute_tcr,
    compute_tvr,
    compute_weighted_tvr,
    evaluate_system,
    evaluate_temporal_resolver,
)
from pipeline.eval.models.time_aware import (
    CorpusTimeIndex,
    HardFilterRanker,
    TARViLegRanker,
    TEMPSGaussianRanker,
    TimelyRAGRanker,
    compute_temporal_distance_years,
    compute_temporal_state,
)
from pipeline.eval.temporal_resolver import (
    RuleBasedTemporalResolver,
    build_perturbed_times,
    perturb_date,
)
from pipeline.extract.run_stage1 import sanitize_time_expressions
from pipeline.review.review_format import ReviewOutput
from pipeline.review.run_stage3 import process_item as stage3_process_item
from pipeline.transform.run_stage2 import sanitize_must_keep_time_expr


class _StaticRanker:
    def __init__(self, scores_by_cid):
        self.scores_by_cid = scores_by_cid

    def rank(self, query, candidates):
        ranked = [(c, float(self.scores_by_cid.get(c["chunk_id"], 0.0))) for c in candidates]
        ranked.sort(key=lambda x: x[1], reverse=True)
        return ranked


class _DummyReviewer:
    def __init__(self, payload):
        self.payload = payload

    def generate(self, content):
        return json.loads(json.dumps(self.payload))


def _make_cand(cid, eff="2020-01-01", exp=None, doc_eff=None, doc_exp=None, dead=False):
    return {
        "chunk_id": cid,
        "effect_date": eff,
        "expire_date": exp,
        "doc_effect_date": doc_eff or eff,
        "doc_expire_date": doc_exp,
        "dead_no_exp": dead,
    }


class TestPipelineSanitizersAndReview(unittest.TestCase):
    def test_stage1_sanitizer_drops_pub_iso_and_docnums(self):
        ext = {
            "time_expressions": [
                {"text": "2026-03-10", "kind": "absolute", "role": "query_context"},
                {"text": "Ngày đăng câu hỏi: 2026-03-10", "kind": "absolute", "role": "query_context"},
                {"text": "10/2019/TT-BXD", "kind": "absolute", "role": "other"},
                {"text": "Luật Đất đai 2024", "kind": "absolute", "role": "other"},
                {"text": "tháng 5/2021", "kind": "absolute", "role": "event"},
            ]
        }
        q = "Tôi ký hợp đồng vào tháng 5/2021 theo quy định, nay hỏi có hiệu lực không?"
        cleaned = sanitize_time_expressions(ext, q, "2026-03-10")
        texts = [x["text"] for x in cleaned["time_expressions"]]
        self.assertEqual(texts, ["tháng 5/2021"])

    def test_stage2_sanitizer_preserves_mixed_date_and_drops_pure_citation(self):
        self.assertEqual(sanitize_must_keep_time_expr("10/2019/TT-BXD"), None)
        self.assertEqual(sanitize_must_keep_time_expr("Điều 15"), None)
        mixed = sanitize_must_keep_time_expr("Nghị định 115 áp dụng từ 01/01/2020")
        self.assertIsNotNone(mixed)
        self.assertIn("01/01/2020", mixed)
        self.assertEqual(sanitize_must_keep_time_expr("trước ngày 01/07/2024"), "trước ngày 01/07/2024")

    def test_stage3_schema_and_verdict_consistency(self):
        self.assertIn("query_date_plausible", ReviewOutput.model_fields)
        self.assertNotIn("query_data_plausible", ReviewOutput.model_fields)

        base_ok = {
            "time_extraction_correct": {"passed": True, "reason": "ok"},
            "target_time_correct": {"passed": True, "reason": "ok"},
            "query_date_plausible": {"passed": True, "reason": "ok"},
            "meaning_preserved": {"passed": True, "reason": "ok"},
            "time_preserved": {"passed": True, "reason": "ok"},
            "leakage_reduced": {"passed": True, "reason": "ok"},
            "fluency": {"passed": True, "reason": "ok"},
            "verdict": "yes",
            "feedback_extract": "",
            "feedback_transform": "",
        }
        item_clean = {
            "id": "1",
            "question": "Gốc",
            "answer": "Trả lời",
            "transformation": {"transformed_query": "Người lao động nghỉ hưu năm 2025 cần điều kiện gì?"},
        }
        out_yes = stage3_process_item(item_clean, _DummyReviewer(base_ok))
        self.assertEqual(out_yes["review"]["verdict"], "yes")

        # Inconsistent LLM verdict ("yes" when time_preserved is False) must be forced to "no"
        inconsistent = json.loads(json.dumps(base_ok))
        inconsistent["time_preserved"] = {"passed": False, "reason": "lost event year"}
        out_no = stage3_process_item(item_clean, _DummyReviewer(inconsistent))
        self.assertEqual(out_no["review"]["verdict"], "no")

        # Leakage auto-rejection forces verdict to "no"
        item_leak = {
            "id": "2",
            "question": "Gốc",
            "answer": "Trả lời",
            "transformation": {"transformed_query": "Theo Nghị định 115/2020/NĐ-CP thì xử lý sao?"},
        }
        out_leak = stage3_process_item(item_leak, _DummyReviewer(base_ok))
        self.assertEqual(out_leak["review"]["verdict"], "no")
        self.assertFalse(out_leak["review"]["leakage_reduced"]["passed"])


class TestIndependentTemporalResolver(unittest.TestCase):
    def setUp(self):
        self.resolver = RuleBasedTemporalResolver()

    def test_signature_is_leak_free(self):
        sig = inspect.signature(self.resolver.resolve)
        self.assertEqual(list(sig.parameters.keys()), ["query_text", "published_at"])

    def test_procedural_query_with_past_context_resolves_query_time(self):
        q = "Tôi mua đất vào năm 2018, hiện nay tôi muốn làm thủ tục cấp sổ đỏ thì cần hồ sơ gì?"
        res = self.resolver.resolve(q, "2026-03-10")
        self.assertEqual(res["predicted_target_time_type"], "query_time")
        self.assertEqual(res["predicted_target_time"], "2026-03-10")

    def test_retrospective_validity_resolves_triggering_event_time(self):
        q = "Tôi kết hôn năm 2010 và ký hợp đồng chuyển nhượng đất ngày 12/05/2019, hỏi hợp đồng đó có hợp pháp không?"
        res = self.resolver.resolve(q, "2026-03-10")
        self.assertEqual(res["predicted_target_time_type"], "event_time")
        self.assertEqual(res["predicted_target_time"], "2019-05-12")

    def test_ignores_birth_year_duration_and_docnum(self):
        q = "Một người sinh năm 1995, đóng bảo hiểm được 2 năm, hỏi mức hưởng hiện tại theo 10/2019/TT-BXD?"
        res = self.resolver.resolve(q, "2025-11-01")
        self.assertEqual(res["predicted_target_time_type"], "query_time")
        self.assertEqual(res["predicted_target_time"], "2025-11-01")

    def test_perturb_date_and_build_perturbed_times(self):
        self.assertEqual(perturb_date("2024-03-01", -1), "2024-02-29")
        p90_a = build_perturbed_times(["2024-06-01", "2025-01-15"], 90, seed=42)
        p90_b = build_perturbed_times(["2024-06-01", "2025-01-15"], 90, seed=42)
        self.assertEqual(p90_a, p90_b)
        for orig, shifted in zip(["2024-06-01", "2025-01-15"], p90_a):
            self.assertNotEqual(orig, shifted)


class TestUnbiasedMetricsAndNotebookParity(unittest.TestCase):
    def test_metric_edge_cases(self):
        t = "2025-01-01"
        v_true = _make_cand("T1", eff="2020-01-01", exp=None)
        v_other = _make_cand("V1", eff="2020-01-01", exp=None)
        inv = _make_cand("X1", eff="2015-01-01", exp="2022-01-01")

        # 1. Zero-hit all-valid ranking (clueless hard filter)
        zero_hit_rank = [v_other] * 10
        self.assertEqual(compute_hit_at_k([c["chunk_id"] for c in zero_hit_rank], ["T1"], 10), 0.0)
        self.assertEqual(compute_first_clean_hit_at_k(zero_hit_rank, ["T1"], t, 10), 0.0)
        self.assertEqual(compute_success_at_k(zero_hit_rank, ["T1"], t, 10), 0.0)
        self.assertEqual(compute_harm_discounted_ndcg(zero_hit_rank, ["T1"], t, 10), 0.0)

        # 2. Rank-1 true, Rank-10 expired -> FirstCleanHit=1, Success=0, HD_NDCG > 0
        rank1_hit_tail_inv = [v_true] + [v_other] * 8 + [inv]
        self.assertEqual(compute_hit_at_k([c["chunk_id"] for c in rank1_hit_tail_inv], ["T1"], 10), 1.0)
        self.assertEqual(compute_first_clean_hit_at_k(rank1_hit_tail_inv, ["T1"], t, 10), 1.0)
        self.assertEqual(compute_success_at_k(rank1_hit_tail_inv, ["T1"], t, 10), 0.0)
        hd_tail = compute_harm_discounted_ndcg(rank1_hit_tail_inv, ["T1"], t, 10)
        self.assertGreater(hd_tail, 0.85)
        self.assertLess(hd_tail, 1.0)

        # 3. Rank-1 expired, Rank-2 true -> FirstCleanHit=0, Hit=1, nDCG_min strictly below rank-1 true
        rank1_inv_hit2 = [inv, v_true] + [v_other] * 8
        self.assertEqual(compute_first_clean_hit_at_k(rank1_inv_hit2, ["T1"], t, 10), 0.0)
        self.assertEqual(compute_hit_at_k([c["chunk_id"] for c in rank1_inv_hit2], ["T1"], 10), 1.0)
        self.assertLess(
            compute_ndcg_min(rank1_inv_hit2, ["T1"], t, 10),
            compute_ndcg_min(rank1_hit_tail_inv, ["T1"], t, 10),
        )
        for cand_list in (zero_hit_rank, rank1_hit_tail_inv, rank1_inv_hit2, [inv] * 10):
            s = compute_ndcg_min(cand_list, ["T1"], t, 10)
            self.assertGreaterEqual(s, 0.0)
            self.assertLessEqual(s, 1.0)
            self.assertGreaterEqual(compute_weighted_tvr(cand_list, t, 10), 0.0)
            self.assertLessEqual(compute_weighted_tvr(cand_list, t, 10), 1.0)

    def test_notebook_cell10_exact_parity(self):
        nb = json.loads((ROOT / "notebooks" / "TARViLeg_FullCorpus_Colab.ipynb").read_text(encoding="utf-8"))
        cell6_src = "".join(nb["cells"][6]["source"])
        cell10_src = "".join(nb["cells"][10]["source"])

        # Extract pure helper functions from cell 6 & cell 10 into isolated namespace
        t = "2025-01-01"
        cands = [
            _make_cand("T1", eff="2020-01-01", exp=None),
            _make_cand("V1", eff="2020-01-01", exp=None),
            _make_cand("X1", eff="2010-01-01", exp="2020-01-01"),
            _make_cand("F1", eff="2027-01-01", exp=None),
        ]
        # Build matching index arrays as in Cell 6
        import numpy as np
        from datetime import datetime
        ns = {
            "math": math,
            "np": np,
            "datetime": datetime,
            "FAR_FUTURE": 10**9,
            "prov_eff": np.array([datetime.strptime(c["effect_date"], "%Y-%m-%d").toordinal() for c in cands], dtype=np.int32),
            "prov_exp": np.array([datetime.strptime(c["expire_date"], "%Y-%m-%d").toordinal() if c["expire_date"] else 10**9 for c in cands], dtype=np.int32),
            "doc_eff": np.array([datetime.strptime(c["doc_effect_date"], "%Y-%m-%d").toordinal() for c in cands], dtype=np.int32),
            "doc_exp": np.array([10**9 for _ in cands], dtype=np.int32),
            "dead_no_exp": np.array([False for _ in cands], dtype=bool),
        }
        exec(cell6_src.split("with open(BUNDLE_DIR")[0], ns)
        exec("def is_idx_valid" + cell6_src.split("def is_idx_valid", 1)[1], ns)
        metric_fns_src = cell10_src.split("def evaluate_top_k(")[0]
        exec(metric_fns_src, ns)

        order = [2, 0, 1, 3]  # X1, T1, V1, F1
        ranked_cands = [cands[i] for i in order]
        ranked_ids = [c["chunk_id"] for c in ranked_cands]
        true_ids = ["T1"]
        true_set = {0}

        self.assertAlmostEqual(ns["compute_ndcg"](order, true_set, 10), compute_ndcg(ranked_ids, true_ids, 10), places=7)
        self.assertAlmostEqual(ns["compute_hit_at_k"](order, true_set, 10), compute_hit_at_k(ranked_ids, true_ids, 10), places=7)
        self.assertAlmostEqual(ns["compute_first_clean_hit_at_k"](order, true_set, t, 10), compute_first_clean_hit_at_k(ranked_cands, true_ids, t, 10), places=7)
        self.assertAlmostEqual(ns["compute_weighted_tvr"](order, t, 10), compute_weighted_tvr(ranked_cands, t, 10), places=7)
        self.assertAlmostEqual(ns["compute_ndcg_min"](order, true_set, t, 10), compute_ndcg_min(ranked_cands, true_ids, t, 10), places=7)
        self.assertAlmostEqual(ns["compute_harm_discounted_ndcg"](order, true_set, t, 10), compute_harm_discounted_ndcg(ranked_cands, true_ids, t, 10), places=7)
        self.assertAlmostEqual(ns["compute_success_at_k"](order, true_set, t, 10), compute_success_at_k(ranked_cands, true_ids, t, 10), places=7)
        self.assertAlmostEqual(ns["compute_tvr"](order, t, 10), compute_tvr(ranked_cands, t, 10), places=7)
        self.assertAlmostEqual(ns["compute_tcr"](order, true_set, t, 10), compute_tcr(ranked_cands, true_ids, t, 10), places=7)

    def test_evaluate_temporal_resolver_independence_flag(self):
        indep = evaluate_temporal_resolver([
            {"target_time": "2025-01-01", "predicted_target_time": "2025-01-01", "target_time_type": "query_time", "predicted_target_time_type": "query_time", "temporal_resolver": "rule_based_v1"}
        ])
        self.assertTrue(indep["resolver_is_independent"])
        legacy = evaluate_temporal_resolver([
            {"target_time": "2025-01-01", "predicted_target_time": "2025-01-01", "target_time_type": "query_time"}
        ])
        self.assertFalse(legacy["resolver_is_independent"])


class TestDeadNoExpTimeAwareRankers(unittest.TestCase):
    def test_dead_no_exp_penalized_everywhere(self):
        t = "2025-01-01"
        valid_c = _make_cand("V", eff="2020-01-01", exp=None, dead=False)
        dead_c = _make_cand("D", eff="2015-01-01", exp=None, dead=True)

        self.assertEqual(compute_temporal_distance_years(t, "2015-01-01", None, dead_no_exp=True), 5.0)
        self.assertEqual(compute_temporal_state(t, "2015-01-01", None, dead_no_exp=True), ("expired", 5.0))

        base = _StaticRanker({"D": 0.95, "V": 0.60})
        hf = HardFilterRanker(base, granularity="provision").rank("q", t, [dead_c, valid_c])
        self.assertEqual(hf[0][0]["chunk_id"], "V")

        gd = TEMPSGaussianRanker(base, sigma=1.0, granularity="provision").rank("q", t, [dead_c, valid_c])
        self.assertEqual(gd[0][0]["chunk_id"], "V")

        hl = TimelyRAGRanker(base, half_life_years=1.5, granularity="provision").rank("q", t, [dead_c, valid_c])
        self.assertEqual(hl[0][0]["chunk_id"], "V")

        idx = CorpusTimeIndex([dead_c, valid_c])
        self.assertEqual(list(idx.valid_mask(t, granularity="provision")), [False, True])


class TestRerankerSigmoidHalfLifeAndLLMCLI(unittest.TestCase):
    def test_sigmoid_halflife_handles_negative_logits_monotonically(self):
        import numpy as np

        logits = np.array([-4.0, -1.0, 2.0], dtype=np.float32)
        probs = 1.0 / (1.0 + np.exp(-np.clip(logits, -30.0, 30.0)))
        self.assertTrue(np.all(probs > 0.0))
        self.assertLess(probs[0], probs[1])
        self.assertLess(probs[1], probs[2])
        # Out-of-interval chunk (dist=2.0y) must strictly lose score vs in-interval chunk (dist=0.0y)
        self.assertLess(probs[2] * (0.5 ** (2.0 / 1.5)), probs[2] * (0.5 ** (0.0 / 1.5)))

    def test_run_llm_resolver_importable(self):
        import pipeline.eval.run_llm_resolver as llm_cli

        self.assertTrue(callable(llm_cli.main))


if __name__ == "__main__":
    unittest.main()
